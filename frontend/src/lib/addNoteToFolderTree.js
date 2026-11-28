export function addNoteToFolderTree(tree, note) {
  if (!note.folder_id) {
    return tree;
  }

  let changed = false;
  const updatedTree = tree.map((node) => {
    if (node.id === note.folder_id) {
      changed = true;
      return {
        ...node,
        notes: [
          note,
          ...(node.notes || []).filter((existingNote) => existingNote.id !== note.id),
        ],
      };
    }

    const children = node.children || [];
    const updatedChildren = addNoteToFolderTree(children, note);
    if (updatedChildren === children) {
      return node;
    }

    changed = true;
    return { ...node, children: updatedChildren };
  });

  return changed ? updatedTree : tree;
}
