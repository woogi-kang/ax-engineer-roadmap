import { initializeApp, getApps, getApp } from "firebase/app";
import { getFirestore, connectFirestoreEmulator } from "firebase/firestore";
import { getAuth, connectAuthEmulator } from "firebase/auth";

// 브라우저에 그대로 보이는 값이에요. 비밀이 아니라 "어느 프로젝트인지" 알려 주는 주소예요.
const firebaseConfig = {
  apiKey: process.env.NEXT_PUBLIC_FIREBASE_API_KEY,
  authDomain: process.env.NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN,
  projectId: process.env.NEXT_PUBLIC_FIREBASE_PROJECT_ID,
  appId: process.env.NEXT_PUBLIC_FIREBASE_APP_ID,
};

// 개발 서버가 파일을 다시 읽어도 앱은 한 번만 만들어요.
export const app = getApps().length ? getApp() : initializeApp(firebaseConfig);
export const db = getFirestore(app);
export const auth = getAuth(app);

// 에뮬레이터로 연습할 때만 켜요. 한 번만 연결해야 해요.
const g = globalThis as { __emulatorConnected?: boolean };
if (process.env.NEXT_PUBLIC_FIREBASE_EMULATOR === "1" && !g.__emulatorConnected) {
  connectFirestoreEmulator(db, "127.0.0.1", 8080);
  connectAuthEmulator(auth, "http://127.0.0.1:9099", { disableWarnings: true });
  g.__emulatorConnected = true;
}
