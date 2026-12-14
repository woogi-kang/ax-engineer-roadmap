import { libCounts } from "@/lib/home";
import type { LibKey } from "@/lib/site";
import LibraryTabs from "./LibraryTabs";

export default function LibTiles({ on }: { on: LibKey }) {
  return <LibraryTabs on={on} counts={libCounts()} />;
}
