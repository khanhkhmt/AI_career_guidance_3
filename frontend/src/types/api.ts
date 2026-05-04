export interface ApiError {
  error: {
    code: string;
    message: string;
    details: Record<string, unknown>;
  };
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: "student" | "counselor" | "admin";
}

export interface LoginResponse {
  access_token: string;
  token_type: "bearer";
  user: User;
}
