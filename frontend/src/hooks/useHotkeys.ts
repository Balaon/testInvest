import { useEffect } from "react";

type HotkeyMap = Record<string, () => void>;

export function useHotkeys(map: HotkeyMap) {
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      const key = `${e.ctrlKey ? "ctrl+" : ""}${e.shiftKey ? "shift+" : ""}${e.key.toLowerCase()}`;
      if (map[key]) {
        e.preventDefault();
        map[key]();
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [map]);
}
