// Typed API client. Types in schema.d.ts are generated from the backend's OpenAPI
// schema with `make api`; regenerate them after changing the API.
import createClient from 'openapi-fetch'

import type { paths } from './schema'

export const api = createClient<paths>()
