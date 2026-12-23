type Kind = "python" | "sql" | "js" | "replay" | "html" | "dom" | "react";
type Cell = { id: string; kind?: Kind; chain?: string; code?: string; noseed?: boolean };
export type PracticeData = { kind: Kind; cells: Cell[]; setup?: string; packages?: string[]; prompt?: string };
export type Job = Omit<PracticeData, "kind" | "cells"> & { prelude: string[]; code: string };
export function jobOf(data: PracticeData, cell: Cell, code: string): Job;
