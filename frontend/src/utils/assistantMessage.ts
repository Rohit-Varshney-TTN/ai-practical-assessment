/**
 * Client-side cleanup for assistant text (defense in depth if the API ever leaks wrappers).
 */
export function sanitizeAssistantContent(text: string): string {
  if (!text) {
    return "";
  }

  const lines: string[] = [];
  let inBlock = false;
  for (const line of text.split("\n")) {
    const stripped = line.trim();
    if (line.includes("Content between UNTRUSTED DATA markers")) {
      continue;
    }
    if (stripped.startsWith("----- BEGIN UNTRUSTED DATA")) {
      inBlock = true;
      continue;
    }
    if (stripped.startsWith("----- END UNTRUSTED DATA")) {
      inBlock = false;
      continue;
    }
    if (inBlock) {
      continue;
    }
    lines.push(line);
  }

  return lines.join("\n").replace(/\n{3,}/g, "\n\n").trim();
}

/** Split simple **bold** segments for chat rendering. */
export function splitAssistantBoldSegments(
  text: string,
): Array<{ bold: boolean; text: string }> {
  const parts: Array<{ bold: boolean; text: string }> = [];
  const pattern = /\*\*(.+?)\*\*/g;
  let lastIndex = 0;
  let match = pattern.exec(text);
  while (match) {
    if (match.index > lastIndex) {
      parts.push({ bold: false, text: text.slice(lastIndex, match.index) });
    }
    parts.push({ bold: true, text: match[1] ?? "" });
    lastIndex = pattern.lastIndex;
    match = pattern.exec(text);
  }
  if (lastIndex < text.length) {
    parts.push({ bold: false, text: text.slice(lastIndex) });
  }
  if (parts.length === 0) {
    parts.push({ bold: false, text });
  }
  return parts;
}