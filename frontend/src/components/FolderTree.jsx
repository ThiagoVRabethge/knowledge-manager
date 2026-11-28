import {
  ChevronDown,
  ChevronRight,
  FilePlus2,
  Folder,
  FolderPlus,
  Trash2,
} from "lucide-react";
import { cn } from "@/lib/cn";
import { CreateFolderDialog } from "./CreateFolderDialog";
import { CreateNoteDialog } from "./CreateNoteDialog";

export function FolderTreeNode({
  node,
  level = 0,
  selectedNoteId,
  expandedIds,
  onToggleExpand,
  onSelectNote,
  onCreateFolder,
  onCreateNote,
  onDeleteFolder,
  onDeleteNote,
}) {
  const children = node.children || [];
  const notes = node.notes || [];
  const isExpanded = expandedIds.has(node.id);
  const hasChildren = children.length > 0 || notes.length > 0;

  return (
    <div className="folder-node">
      <div className="folder-row">
        <button
          type="button"
          className="folder-toggle"
          aria-label={`${isExpanded ? "Recolher" : "Expandir"} pasta ${node.name}`}
          aria-expanded={isExpanded}
          onClick={() => onToggleExpand(node.id)}
        >
          {isExpanded ? (
            <ChevronDown size={16} />
          ) : (
            <ChevronRight size={16} />
          )}
        </button>
        <Folder size={17} className="folder-row-icon" aria-hidden="true" />
        <button
          type="button"
          className="folder-name"
          title={node.name}
          onClick={() => onToggleExpand(node.id)}
        >
          {node.name}
        </button>
        <div className="folder-row-actions">
          <CreateFolderDialog
            parentId={node.id}
            onCreate={onCreateFolder}
            trigger={
              <button
                type="button"
                className="icon-button folder-action"
                title="Criar subpasta"
                aria-label={`Criar subpasta em ${node.name}`}
              >
                <FolderPlus size={16} />
              </button>
            }
          />
          <CreateNoteDialog
            folderId={node.id}
            onCreate={onCreateNote}
            trigger={
              <button
                type="button"
                className="icon-button folder-action"
                title="Criar nota nesta pasta"
                aria-label={`Criar nota em ${node.name}`}
              >
                <FilePlus2 size={16} />
              </button>
            }
          />
          <button
            type="button"
            className="icon-button folder-action folder-delete"
            title="Excluir pasta"
            aria-label={`Excluir pasta ${node.name}`}
            onClick={() => onDeleteFolder(node.id)}
          >
            <Trash2 size={15} />
          </button>
        </div>
      </div>

      {isExpanded && (
        <div className="folder-children">
          {children.map((child) => (
            <FolderTreeNode
              key={child.id}
              node={child}
              level={level + 1}
              selectedNoteId={selectedNoteId}
              expandedIds={expandedIds}
              onToggleExpand={onToggleExpand}
              onSelectNote={onSelectNote}
              onCreateFolder={onCreateFolder}
              onCreateNote={onCreateNote}
              onDeleteFolder={onDeleteFolder}
              onDeleteNote={onDeleteNote}
            />
          ))}
          {notes.map((note) => (
            <div className="sidebar-note-row folder-note-row" key={note.id}>
              <button
                type="button"
                className={cn(
                  "sidebar-item sidebar-note-item",
                  selectedNoteId === note.id && "is-selected"
                )}
                onClick={() => onSelectNote(note.id)}
              >
                <span className="sidebar-item-dot" />
                <span className="sidebar-item-label">{note.title}</span>
              </button>
              <button
                type="button"
                className="icon-button sidebar-delete"
                aria-label={`Excluir nota ${note.title}`}
                title="Excluir nota"
                onClick={() => onDeleteNote(note.id)}
              >
                <Trash2 size={15} />
              </button>
            </div>
          ))}
          {!hasChildren && (
            <p className="folder-empty">Esta pasta está vazia.</p>
          )}
        </div>
      )}
    </div>
  );
}
