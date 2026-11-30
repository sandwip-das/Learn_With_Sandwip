export type LocaleCode = "en" | "bn";

export interface ApiErrorEnvelope {
  error: {
    status_code: number;
    code: string;
    details: unknown;
  };
}

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}
