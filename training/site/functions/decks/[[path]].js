import manifest from "../../../pdf-manifest.json" with { type: "json" };
import { servePdf } from "../../lib/pdf-route.mjs";

export const onRequest = context => servePdf(context, manifest);
