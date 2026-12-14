import manifest from "../../../pdf-manifest.json";
import { servePdf } from "../../lib/pdf-route.mjs";

export const onRequest = context => servePdf(context, manifest);
