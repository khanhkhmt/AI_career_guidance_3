import { apiRequest, clearAccessToken, setAccessToken } from "./client";
import type { LoginResponse, User } from "../types/api";

export async function login(email: string, password: string): Promise<User> {
  clearAccessToken();
  const response = await apiRequest<LoginResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
  setAccessToken(response.access_token);
  return response.user;
}

export function getCurrentUser(): Promise<User> {
  return apiRequest<User>("/auth/me");
}
