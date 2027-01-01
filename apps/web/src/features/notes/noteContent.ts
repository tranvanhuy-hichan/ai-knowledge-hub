function escape(text: string): string {
  return text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

/** Notes written before the editor are plain text; turn their lines into paragraphs. */
export function toHtml(content: string): string {
  if (content.startsWith('<')) {
    return content;
  }
  return content.split('\n').map((line) => `<p>${escape(line)}</p>`).join('');
}

/** The words of a note without its formatting, one line per block. */
export function toText(content: string): string {
  const spaced = toHtml(content).replace(/<\/(p|h[1-6]|li|blockquote)>/g, '$&\n');
  const page = new DOMParser().parseFromString(spaced, 'text/html');
  return (page.body.textContent ?? '').replace(/\n{2,}/g, '\n').trim();
}
