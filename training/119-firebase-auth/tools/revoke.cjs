// Revokes a user's refresh tokens with the Admin SDK of the next-cafe clone (cwd), against the Auth emulator.
// Same call a server would make when a password leaks: every session cookie made before now stops passing
// verifySessionCookie(value, true). Usage (from the clone): node --env-file=.env.local <this file> a@example.com
const { createRequire } = require("node:module");
const req = createRequire(process.cwd() + "/package.json");
const { cert, initializeApp } = req("firebase-admin/app");
const { getAuth } = req("firebase-admin/auth");

initializeApp({
  credential: cert({
    projectId: process.env.FIREBASE_PROJECT_ID,
    clientEmail: process.env.FIREBASE_CLIENT_EMAIL,
    privateKey: process.env.FIREBASE_PRIVATE_KEY.replace(/\\n/g, "\n"),
  }),
});

(async () => {
  const auth = getAuth();
  const user = await auth.getUserByEmail(process.argv[2]);
  await auth.revokeRefreshTokens(user.uid);
  const after = await auth.getUser(user.uid);
  console.log("revoked", user.email, "tokensValidAfterTime", after.tokensValidAfterTime);
})();
