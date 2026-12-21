import Counter from "./Counter";
import Batch from "./Batch";
import Later from "./Later";
import Commit from "./Commit";
import TypeSwap from "./TypeSwap";
import Keys from "./Keys";
import Hooks from "./Hooks";
import Effect from "./Effect";
import TooMany from "./TooMany";
import Push from "./Push";
import Loop from "./Loop";
import type { ComponentType } from "react";

export const demos: Record<string, ComponentType> = {
  counter: Counter, batch: Batch, later: Later, commit: Commit, type: TypeSwap,
  keys: Keys, hooks: Hooks, effect: Effect, toomany: TooMany, push: Push, loop: Loop,
};
