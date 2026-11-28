export function addFolderToTree(tree, parentId, folder) {
  if (!parentId) {
    return [...tree, { ...folder, children: [], notes: [] }];
  }

  let changed = false;
  const updatedTree = tree.map((node) => {
    if (node.id === parentId) {
      changed = true;
      return {
        ...node,
        children: [...(node.children || []), { ...folder, children: [], notes: [] }],
      };
    }

    const children = node.children || [];
    const updatedChildren = addFolderToTree(children, parentId, folder);
    if (updatedChildren === children) return node;

    changed = true;
    return { ...node, children: updatedChildren };
  });

  return changed ? updatedTree : tree;
}
