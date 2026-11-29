/** Thin fetch wrapper: backend base URL, automatic Supabase bearer token, timeouts, typed errors. */
import { apiBaseUrl } from "./env"
import { supabase } from "./supabase"

const DEFAULT_TIMEOUT_MS = 30_000

export class ApiError extends Error {
  readonly statusCode: number
  readonly responseBody: unknown
  readonly isNetworkError: boolean

  constructor(
    message: string,
    errorOptions: {
      statusCode: number
      responseBody?: unknown
      isNetworkError?: boolean
    },
  ) {
    super(message)
    this.name = "ApiError"
    this.statusCode = errorOptions.statusCode
    this.responseBody = errorOptions.responseBody
    this.isNetworkError = errorOptions.isNetworkError ?? false
  }
}

async function buildAuthorizationHeader(): Promise<Record<string, string>> {
  const { data: sessionData } = await supabase.auth.getSession()
  const accessToken = sessionData.session?.access_token
  return accessToken ? { Authorization: `Bearer ${accessToken}` } : {}
}

export async function request<T>(
  path: string,
  requestOptions: RequestInit & { timeoutMs?: number } = {},
): Promise<T> {
  const { timeoutMs = DEFAULT_TIMEOUT_MS, headers, ...remainingRequestOptions } =
    requestOptions

  const abortController = new AbortController()
  const timeoutId = setTimeout(() => abortController.abort(), timeoutMs)

  const requestUrl = `${apiBaseUrl.replace(/\/$/, "")}${path}`

  let response: Response
  try {
    response = await fetch(requestUrl, {
      ...remainingRequestOptions,
      headers: {
        "Content-Type": "application/json",
        ...(await buildAuthorizationHeader()),
        ...(headers ?? {}),
      },
      signal: abortController.signal,
    })
  } catch (caughtError) {
    clearTimeout(timeoutId)
    if (caughtError instanceof DOMException && caughtError.name === "AbortError") {
      throw new ApiError("Request timed out", {
        statusCode: 0,
        isNetworkError: true,
      })
    }
    // CORS / offline / DNS — distinguishable from HTTP error responses
    throw new ApiError("Network error", { statusCode: 0, isNetworkError: true })
  }

  clearTimeout(timeoutId)

  const responseBody = await parseResponseBody(response)

  if (!response.ok) {
    throw new ApiError(`Request failed with status ${response.status}`, {
      statusCode: response.status,
      responseBody,
    })
  }

  return responseBody as T
}

async function parseResponseBody(response: Response): Promise<unknown> {
  const responseText = await response.text()
  if (!responseText) return null
  try {
    return JSON.parse(responseText)
  } catch {
    return responseText
  }
}
