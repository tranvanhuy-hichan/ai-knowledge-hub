/** Files of a drop, walking into folders. The plain list of a drop holds a folder as one unreadable entry. */
export async function droppedFiles(data: DataTransfer): Promise<File[]> {
  // the entries must be taken now: the browser empties the list once the handler waits
  const entries = Array.from(data.items).map((item) => item.webkitGetAsEntry()).filter((entry) => entry !== null);
  if (entries.length === 0) {
    return Array.from(data.files);
  }
  const files: File[] = [];
  for (const entry of entries) {
    await collect(entry as FileSystemEntry, files);
  }
  return files;
}

async function collect(entry: FileSystemEntry, into: File[]): Promise<void> {
  if (entry.isFile) {
    into.push(await new Promise<File>((resolve, reject) => (entry as FileSystemFileEntry).file(resolve, reject)));
    return;
  }
  const reader = (entry as FileSystemDirectoryEntry).createReader();
  // a folder is read in batches until an empty one
  for (;;) {
    const batch = await new Promise<FileSystemEntry[]>((resolve, reject) => reader.readEntries(resolve, reject));
    if (batch.length === 0) {
      return;
    }
    for (const child of batch) {
      await collect(child, into);
    }
  }
}
