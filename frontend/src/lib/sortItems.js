function compareNames(first, second) {
  const firstName = first.name ?? first.title ?? "";
  const secondName = second.name ?? second.title ?? "";
  return (
    firstName.localeCompare(secondName, "pt-BR", {
      sensitivity: "base",
      numeric: true,
    }) || String(first.id).localeCompare(String(second.id))
  );
}

export function sortItems(items, sortOrder) {
  const sortedItems = [...items];
  if (sortOrder === "name_asc") return sortedItems.sort(compareNames);

  const dateField = sortOrder.startsWith("created_")
    ? "created_at"
    : "updated_at";
  const descending = sortOrder.endsWith("newest");

  return sortedItems.sort((first, second) => {
    const firstDate = Date.parse(first[dateField] || "");
    const secondDate = Date.parse(second[dateField] || "");
    if (firstDate === secondDate) return compareNames(first, second);
    if (!Number.isFinite(firstDate)) return 1;
    if (!Number.isFinite(secondDate)) return -1;
    return descending ? secondDate - firstDate : firstDate - secondDate;
  });
}

export function sortFolderTree(tree, sortOrder) {
  return sortItems(
    tree.map((folder) => ({
      ...folder,
      children: sortFolderTree(folder.children || [], sortOrder),
      notes: sortItems(folder.notes || [], sortOrder),
    })),
    sortOrder
  );
}
