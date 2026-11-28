export function removeNoteFromFolderTree(tree, noteId) {
  let changed = false;
  const updatedTree = tree.map((node) => {
    const notes = node.notes || [];
    const updatedNotes = notes.filter((note) => note.id !== noteId);
    const children = node.children || [];
    const updatedChildren = removeNoteFromFolderTree(children, noteId);

    if (updatedNotes.length === notes.length && updatedChildren === children) {
      return node;
    }

    changed = true;
    return { ...node, notes: updatedNotes, children: updatedChildren };
  });

  return changed ? updatedTree : tree;
}
