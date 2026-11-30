# HTTP API Servers

Use this when defining `HttpApi` endpoints, handler groups, HTTP error statuses, or the middleware that renders schema errors and defects.

```ts
import { Effect, Layer, Schema } from "effect"
import { HttpApi, HttpApiBuilder, HttpApiEndpoint, HttpApiGroup } from "effect/http-api"

export class UserNotFound extends Schema.TaggedError<UserNotFound>()(
  "@app/users/UserNotFound",
  { message: Schema.String, userId: UserId },
  { httpApiStatus: 404 },
) {}

export class UsersUnavailable extends Schema.TaggedError<UsersUnavailable>()(
  "@app/users/UsersUnavailable",
  { message: Schema.String },
  { httpApiStatus: 503 },
) {}

export const UsersGroup = HttpApiGroup.make("users").add(
  HttpApiEndpoint.get("get", "/users/:id", {
    params: { id: UserId },
    success: User,
    error: [UserNotFound, UsersUnavailable],
  }),
)

export const Api = HttpApi.make("Api").add(UsersGroup)

export const UsersHandlers = HttpApiBuilder.group(Api, "users", (handlers) =>
  Effect.gen(function* () {
    const users = yield* Users.Service // acquired once, when the group is built

    return handlers.handle("get", ({ params }) => users.get(params.id))
  }),
)

export const ApiLive = HttpApiBuilder.layer(Api).pipe(
  Layer.provide(UsersHandlers),
  Layer.provide(Users.layer),
)
```

## Errors Own Their HTTP Shape

- Define one tagged error per failure a client can tell apart, with its status in the `httpApiStatus` annotation. `HttpApiSchema.status(code)` sets the same annotation on an existing schema.
- List each error in the `error` of exactly the endpoints that can return it. The typed client and the OpenAPI document then show what each endpoint can fail with.
- The service fails with these errors and the handler passes them through. A single generic `ApiError` plus a wrapper that translates domain errors in every handler is the shape this replaces.
- Give a dependency outage its own retryable 5xx. It never shares a status with a business conflict.
- The error's fields are the wire body. Put only client-safe values in them; log the cause at the boundary that maps an internal failure to the HTTP-facing error.
- Changing an error's tag, fields or status changes the contract. Check every client before doing it.

## Handlers

- Acquire services in the `HttpApiBuilder.group` builder. Read only request-scoped context (current user, tenant) inside a handler.
- Return typed values and let the endpoint's `success` schema encode them. A second `decodeUnknown` pass over the handler's own output adds a failure mode and no safety.
- Decode path, query and payload with branded schemas in the endpoint definition, so services receive branded IDs.

## Schema Errors And Defects

Handle them once, as API-level middleware, not per handler:

- `HttpApiMiddleware.layerProblemDetails()` renders request decoding and response encoding failures as RFC 9457 problems (400 and 500).
- `HttpApiMiddleware.layerSchemaErrorTransform(Middleware, (schemaError, { endpoint, group }) => ...)` maps `HttpApiSchemaError` to the API's own error body. Treat `schemaError.kind` values for response encoding as server faults: log them and answer with a sanitized 500.
- Turn defects into a logged, sanitized 500 in the same place. A 5xx body never carries database, provider or filesystem detail.

Vary schema-error handling per endpoint with an annotation on the endpoint, not by matching endpoint names.
