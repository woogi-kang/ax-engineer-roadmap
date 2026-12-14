type Cell = { id: string; chain?: string; code?: string; noseed?: boolean };
export type PracticeData = { kind: "python" | "sql"; cells: Cell[]; setup?: string; packages?: string[]; prompt?: string };
export type Job = Omit<PracticeData, "kind" | "cells"> & { prelude: string[]; code: string };
export function jobOf(data: PracticeData, cell: Cell, code: string): Job;
