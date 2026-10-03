import { NextResponse, type NextRequest } from "next/server";

const SESSION_COOKIE = "ward_session";
const PUBLIC_PATHS = new Set(["/", "/login"]); // the landing page and sign-in

/** Send visitors without a session cookie to /login. The API still validates every request. */
export function proxy(request: NextRequest) {
  const { pathname, search } = request.nextUrl;
  if (PUBLIC_PATHS.has(pathname) || request.cookies.has(SESSION_COOKIE)) {
    return NextResponse.next();
  }
  const login = new URL("/login", request.url);
  login.searchParams.set("next", pathname + search);
  return NextResponse.redirect(login);
}

export const config = {
  matcher: ["/((?!api|_next/static|_next/image|favicon.ico|.*\\.(?:png|jpg|jpeg|svg|ico|webp)$).*)"],
};
