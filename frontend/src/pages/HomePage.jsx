import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  FilePlus2,
  FileText,
  Link2,
  LogOut,
  Menu,
  PanelRight,
  X,
} from "lucide-react";
import { CollectionItemsPanel } from "@/components/CollectionItemsPanel";
import { AIChatPanel } from "@/components/AIChatPanel";
import { CreateFolderDialog } from "@/components/CreateFolderDialog";
import { CreateNoteDialog } from "@/components/CreateNoteDialog";
import { GithubSyncButton } from "@/components/GithubSyncButton";
import { LoginScreen } from "@/components/LoginScreen";
import { MobileConnections } from "@/components/MobileConnections";
import { NoteEditor } from "@/components/NoteEditor";
import { PWAInstallPrompt } from "@/components/PWAInstallPrompt";
import { Sidebar } from "@/components/Sidebar";
import { Button } from "@/components/Button";
import { useAuth } from "@/contexts/AuthContext";
import { useCollections } from "@/hooks/useCollections";
import { useAIChats } from "@/hooks/useAIChats";
import { useFolders } from "@/hooks/useFolders";
import { useNotes } from "@/hooks/useNotes";

export default function HomePage() {
  const {
    user,
    logout,
    workspaces,
    activeWorkspace,
    selectWorkspace,
    createWorkspace,
    updateWorkspace,
    updateWorkspaceSortOrder,
    deleteWorkspace,
    updateTheme,
    workspaceError,
    loading: authLoading,
  } = useAuth();
  const {
    tree,
    createFolder,
    updateFolder,
    deleteFolder,
    addNoteToFolder,
    removeNoteFromFolder,
    refresh: refreshFolderTree,
  } = useFolders();
  const {
    notes,
    searchNotes,
    getNote,
    refreshNote,
    createNote,
    updateNote,
    deleteNote,
    getLinks,
    getBacklinks,
    refreshNotes,
    uploadImage,
    deleteImage,
    getImageUrl,
    getImageBase64Src,
  } = useNotes();
  const {
    collections,
    createCollection,
    deleteCollection,
    getCollection,
    createItem,
    deleteItem,
  } = useCollections();
  const {
    chats,
    loadError: chatLoadError,
    createChat: createAIChat,
    getChat,
    sendMessage,
    sendMessageStream,
    saveMessageAsNote,
    deleteChat,
  } = useAIChats(activeWorkspace?.id);

  const [selectedNoteId, setSelectedNoteId] = useState();
  const [currentNote, setCurrentNote] = useState(null);
  const [selectedChatId, setSelectedChatId] = useState();
  const [currentChat, setCurrentChat] = useState(null);
  const [links, setLinks] = useState({ links: [], backlinks: [] });
  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false);
  const [mobileConnectionsOpen, setMobileConnectionsOpen] = useState(false);
  const [showConnections, setShowConnections] = useState(false);
  const [expandedIds, setExpandedIds] = useState(new Set());
  const [selectedCollectionId, setSelectedCollectionId] = useState();
  const [currentCollection, setCurrentCollection] = useState(null);
  const [notice, setNotice] = useState("");
  const selectionRequest = useRef(0);
  const activeWorkspaceId = activeWorkspace?.id;
  const activeWorkspaceIdRef = useRef(activeWorkspaceId);
  activeWorkspaceIdRef.current = activeWorkspaceId;

  useEffect(() => {
    if (chatLoadError) setNotice(chatLoadError);
  }, [chatLoadError]);

  const runAction = useCallback(async (action) => {
    setNotice("");
    try {
      return await action();
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "A ação não foi concluída.");
      return false;
    }
  }, []);

  const toggleFolder = useCallback((id) => {
    setExpandedIds((current) => {
      const next = new Set(current);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }, []);

  const clearSelection = useCallback(() => {
    selectionRequest.current += 1;
    setSelectedNoteId(undefined);
    setCurrentNote(null);
    setSelectedChatId(undefined);
    setCurrentChat(null);
    setSelectedCollectionId(undefined);
    setCurrentCollection(null);
    setLinks({ links: [], backlinks: [] });
  }, []);

  useEffect(() => {
    clearSelection();
    setExpandedIds(new Set());
    setShowConnections(false);
  }, [activeWorkspace?.id, clearSelection]);

  const handleSelectNote = useCallback(async (noteId) => {
    const requestId = ++selectionRequest.current;
    setSelectedNoteId(noteId);
    setSelectedChatId(undefined);
    setCurrentChat(null);
    setSelectedCollectionId(undefined);
    setCurrentCollection(null);
    setCurrentNote(null);
    setLinks({ links: [], backlinks: [] });
    setMobileSidebarOpen(false);

    return runAction(async () => {
      const note = await getNote(noteId);
      if (requestId !== selectionRequest.current) return;
      setCurrentNote(note);

      const [noteLinks, backlinks] = await Promise.all([
        getLinks(noteId),
        getBacklinks(noteId),
      ]);
      if (requestId === selectionRequest.current) {
        setLinks({ links: noteLinks, backlinks });
      }
    });
  }, [getNote, getLinks, getBacklinks, runAction]);

  const handleNavigateByTitle = useCallback(async (title) => {
    const found = notes.find(
      (note) => note.title.toLowerCase() === title.toLowerCase()
    );
    if (found) return handleSelectNote(found.id);
  }, [notes, handleSelectNote]);

  const handleSaveNote = useCallback(async (id, updates) => {
    return runAction(async () => {
      const updated = await updateNote(id, updates);
      setCurrentNote(updated);
      if (updates.content !== undefined) {
        const requestId = selectionRequest.current;
        Promise.all([getLinks(id), getBacklinks(id)])
          .then(([noteLinks, backlinks]) => {
            if (requestId === selectionRequest.current) {
              setLinks({ links: noteLinks, backlinks });
            }
          })
          .catch(() => {
            setNotice("Nota salva, mas não foi possível atualizar as conexões.");
          });
      }
      return updated;
    });
  }, [updateNote, getLinks, getBacklinks, runAction]);

  const handleCreateNote = useCallback(async (title, content, folderId) => {
    return runAction(async () => {
      const note = await createNote(title, content, folderId);
      addNoteToFolder(note);
      if (folderId) {
        setExpandedIds((current) => new Set(current).add(folderId));
      }
      clearSelection();
      setSelectedNoteId(note.id);
      setCurrentNote(note);
      setMobileSidebarOpen(false);
      return note;
    });
  }, [createNote, addNoteToFolder, clearSelection, runAction]);

  const handleSaveAIAnswerAsNote = useCallback(async (messageId, data) => {
    const chatId = selectedChatId;
    if (!chatId) return false;
    const workspaceId = activeWorkspaceId;
    const requestId = selectionRequest.current;
    const note = await runAction(async () => {
      if (
        activeWorkspaceIdRef.current !== workspaceId ||
        selectionRequest.current !== requestId
      ) {
        return false;
      }
      return saveMessageAsNote(chatId, messageId, data);
    });
    if (
      !note ||
      activeWorkspaceIdRef.current !== workspaceId ||
      selectionRequest.current !== requestId
    ) {
      return false;
    }

    try {
      await Promise.all([refreshNotes(), refreshFolderTree()]);
      setNotice(`Nota "${note.title}" criada.`);
    } catch (error) {
      setNotice(
        `Nota criada, mas a navegação não foi atualizada: ${error.message}`
      );
    }
    return note;
  }, [
    activeWorkspaceId,
    selectedChatId,
    saveMessageAsNote,
    refreshNotes,
    refreshFolderTree,
    runAction,
  ]);

  const handleDeleteNote = useCallback(async (id) => {
    return runAction(async () => {
      await deleteNote(id);
      removeNoteFromFolder(id);
      if (selectedNoteId === id) clearSelection();
      return true;
    });
  }, [deleteNote, removeNoteFromFolder, selectedNoteId, clearSelection, runAction]);

  const handleCreateFolder = useCallback(async (name, parentId) => {
    return runAction(async () => {
      const folder = await createFolder(name, parentId);
      if (parentId) {
        setExpandedIds((current) => new Set(current).add(parentId));
      }
      return folder;
    });
  }, [createFolder, runAction]);

  const handleMoveNote = useCallback(async (note, folderId) => {
    const workspaceId = activeWorkspaceId;
    return runAction(async () => {
      const updated = await updateNote(note.id, { folder_id: folderId });
      if (activeWorkspaceIdRef.current !== workspaceId) return false;
      removeNoteFromFolder(note.id);
      addNoteToFolder(updated);
      if (folderId) {
        setExpandedIds((current) => new Set(current).add(folderId));
      }
      if (selectedNoteId === note.id) setCurrentNote(updated);
      return updated;
    });
  }, [
    updateNote,
    removeNoteFromFolder,
    addNoteToFolder,
    selectedNoteId,
    activeWorkspaceId,
    runAction,
  ]);

  const handleMoveFolder = useCallback(async (folder, parentId) => {
    const workspaceId = activeWorkspaceId;
    return runAction(async () => {
      const updated = await updateFolder(folder.id, { parent_id: parentId });
      if (activeWorkspaceIdRef.current !== workspaceId) return false;
      if (parentId) {
        setExpandedIds((current) => new Set(current).add(parentId));
      }
      return updated;
    });
  }, [activeWorkspaceId, updateFolder, runAction]);

  const handleDeleteFolder = useCallback(async (id) => {
    return runAction(async () => {
      await deleteFolder(id);
      await refreshNotes();
      return true;
    });
  }, [deleteFolder, refreshNotes, runAction]);

  const handleSelectCollection = useCallback(async (collectionId) => {
    const requestId = ++selectionRequest.current;
    setSelectedCollectionId(collectionId);
    setSelectedNoteId(undefined);
    setCurrentNote(null);
    setSelectedChatId(undefined);
    setCurrentChat(null);
    setCurrentCollection(null);
    setLinks({ links: [], backlinks: [] });
    setMobileSidebarOpen(false);

    return runAction(async () => {
      const collection = await getCollection(collectionId);
      if (requestId === selectionRequest.current) setCurrentCollection(collection);
    });
  }, [getCollection, runAction]);

  const handleSelectChat = useCallback(async (chatId) => {
    const requestId = ++selectionRequest.current;
    setSelectedChatId(chatId);
    setSelectedNoteId(undefined);
    setCurrentNote(null);
    setSelectedCollectionId(undefined);
    setCurrentCollection(null);
    setCurrentChat(null);
    setLinks({ links: [], backlinks: [] });
    setMobileSidebarOpen(false);

    return runAction(async () => {
      const chat = await getChat(chatId);
      if (requestId === selectionRequest.current) setCurrentChat(chat);
      return chat;
    });
  }, [getChat, runAction]);

  const handleCreateChat = useCallback(async () => {
    const workspaceId = activeWorkspaceId;
    const requestId = selectionRequest.current;
    return runAction(async () => {
      const chat = await createAIChat();
      if (
        activeWorkspaceIdRef.current !== workspaceId ||
        selectionRequest.current !== requestId
      ) {
        return false;
      }
      clearSelection();
      setSelectedChatId(chat.id);
      setCurrentChat(chat);
      setMobileSidebarOpen(false);
      return chat;
    });
  }, [activeWorkspaceId, createAIChat, clearSelection, runAction]);

  const handleSendChatMessage = useCallback(async (content, onChunk) => {
    if (!selectedChatId) return false;
    const chatId = selectedChatId;
    const workspaceId = activeWorkspaceId;
    const requestId = selectionRequest.current;
    return runAction(async () => {
      let updated;
      try {
        updated = await sendMessageStream(chatId, content, onChunk);
      } catch (error) {
        if (onChunk) throw error;
        updated = await sendMessage(chatId, content);
      }
      if (
        activeWorkspaceIdRef.current !== workspaceId ||
        selectionRequest.current !== requestId ||
        selectedChatId !== chatId
      ) {
        return false;
      }
      setCurrentChat(updated);
      return updated;
    });
  }, [
    activeWorkspaceId,
    selectedChatId,
    sendMessage,
    sendMessageStream,
    runAction,
  ]);

  const handleDeleteChat = useCallback(async (chatId) => {
    return runAction(async () => {
      await deleteChat(chatId);
      if (selectedChatId === chatId) clearSelection();
      return true;
    });
  }, [deleteChat, selectedChatId, clearSelection, runAction]);

  const handleCreateCollection = useCallback((name) => {
    return runAction(() => createCollection(name));
  }, [createCollection, runAction]);

  const handleUpdateSortOrder = useCallback((sortOrder) => {
    return runAction(() => updateWorkspaceSortOrder(sortOrder));
  }, [updateWorkspaceSortOrder, runAction]);

  const handleDeleteCollection = useCallback(async (id) => {
    return runAction(async () => {
      await deleteCollection(id);
      if (selectedCollectionId === id) clearSelection();
      return true;
    });
  }, [deleteCollection, selectedCollectionId, clearSelection, runAction]);

  const handleAddLink = useCallback(async (collectionId, title, url, description) => {
    return runAction(async () => {
      await createItem(collectionId, title, url, description);
      if (selectedCollectionId === collectionId) {
        setCurrentCollection(await getCollection(collectionId));
      }
      return true;
    });
  }, [createItem, getCollection, selectedCollectionId, runAction]);

  const handleDeleteLink = useCallback(async (itemId) => {
    return runAction(async () => {
      await deleteItem(itemId);
      if (selectedCollectionId) {
        setCurrentCollection(await getCollection(selectedCollectionId));
      }
      return true;
    });
  }, [deleteItem, getCollection, selectedCollectionId, runAction]);

  const handleCreateNoteFromWiki = useCallback(async (title, folderId) => {
    return runAction(async () => {
      const note = await createNote(title, "", folderId);
      addNoteToFolder(note);
      return note;
    });
  }, [createNote, addNoteToFolder, runAction]);

  const handleImagesChange = useCallback(async () => {
    if (currentNote) {
      const requestId = selectionRequest.current;
      const refreshedNote = await refreshNote(currentNote.id);
      if (requestId === selectionRequest.current) setCurrentNote(refreshedNote);
    }
  }, [currentNote, refreshNote]);

  const allNotes = useMemo(() => notes, [notes]);

  if (authLoading) {
    return (
      <main className="app-loading-screen" aria-label="Carregando">
        <img className="app-loading-mark" src="/icon-192.png" alt="" />
        <span>Preparando seu espaço...</span>
      </main>
    );
  }

  if (!user) return <LoginScreen />;
  if (!activeWorkspace) {
    return (
      <main className="app-loading-screen" role="alert">
        <span>
          {workspaceError || "Não foi possível carregar os espaços de trabalho."}
        </span>
        <Button variant="outline" onClick={() => window.location.reload()}>
          Tentar novamente
        </Button>
      </main>
    );
  }

  return (
    <div className="knowledge-app">
      <Sidebar
        key={activeWorkspace?.id}
        tree={tree}
        notes={notes}
        collections={collections}
        workspaces={workspaces}
        activeWorkspace={activeWorkspace}
        sortOrder={activeWorkspace?.sort_order || "name_asc"}
        onSortOrderChange={handleUpdateSortOrder}
        onSelectWorkspace={selectWorkspace}
        onCreateWorkspace={createWorkspace}
        onRenameWorkspace={updateWorkspace}
        onDeleteWorkspace={deleteWorkspace}
        theme={user?.theme}
        onSaveTheme={updateTheme}
        selectedNoteId={selectedNoteId}
        selectedCollectionId={selectedCollectionId}
        chats={chats}
        selectedChatId={selectedChatId}
        expandedIds={expandedIds}
        onToggleExpand={toggleFolder}
        onSelectNote={handleSelectNote}
        onSelectCollection={handleSelectCollection}
        onSelectChat={handleSelectChat}
        onCreateChat={handleCreateChat}
        onDeleteChat={handleDeleteChat}
        onCreateFolder={handleCreateFolder}
        onCreateNote={handleCreateNote}
        onCreateCollection={handleCreateCollection}
        onDeleteFolder={handleDeleteFolder}
        onMoveFolder={handleMoveFolder}
        onMoveNote={handleMoveNote}
        onDeleteNote={handleDeleteNote}
        onDeleteCollection={handleDeleteCollection}
        onSearch={searchNotes}
        mobileOpen={mobileSidebarOpen}
        onMobileClose={() => setMobileSidebarOpen(false)}
      />

      <main className="workspace-main">
        <header className="workspace-header">
          <div className="workspace-heading">
            <button
              type="button"
              className="icon-button mobile-menu-button d-lg-none"
              aria-label="Abrir navegação"
              onClick={() => setMobileSidebarOpen(true)}
            >
              <Menu size={19} />
            </button>
            <div className="min-width-0">
              <span className="workspace-eyebrow">SAPIEN</span>
              <h1 className="workspace-title">
                {currentNote
                  ? "Editor de notas"
                  : currentCollection
                    ? "Coleções"
                    : currentChat || selectedChatId
                      ? "Chat com IA"
                    : activeWorkspace?.name || "Seu espaço de trabalho"}
              </h1>
            </div>
          </div>
          <div className="workspace-header-actions">
            {currentNote && (
              <>
                <button
                  type="button"
                  className={`icon-button connection-toggle d-none d-lg-flex${showConnections ? " is-active" : ""}`}
                  aria-label={showConnections ? "Ocultar conexões" : "Mostrar conexões"}
                  title={showConnections ? "Ocultar conexões" : "Mostrar conexões"}
                  onClick={() => setShowConnections((visible) => !visible)}
                >
                  <PanelRight size={18} />
                </button>
                <button
                  type="button"
                  className="icon-button mobile-connections-button d-lg-none"
                  aria-label="Ver conexões"
                  onClick={() => setMobileConnectionsOpen(true)}
                >
                  <Link2 size={18} />
                </button>
              </>
            )}
            <GithubSyncButton />
            <button
              type="button"
              className="icon-button"
              aria-label="Sair"
              title="Sair"
              onClick={logout}
            >
              <LogOut size={18} />
            </button>
          </div>
        </header>

        {notice && (
          <div className="action-notice" role="alert">
            <span>{notice}</span>
            <button
              type="button"
              className="icon-button"
              aria-label="Fechar mensagem"
              onClick={() => setNotice("")}
            >
              <X size={16} />
            </button>
          </div>
        )}

        <div className="workspace-content">
          <section className="workspace-center">
            {currentChat ? (
              <AIChatPanel
                key={currentChat.id}
                chat={currentChat}
                folders={tree}
                notes={notes}
                onSend={handleSendChatMessage}
                onSaveAsNote={handleSaveAIAnswerAsNote}
              />
            ) : selectedChatId ? (
              <AIChatPanel
                chat={null}
                loadingChat
                onSend={handleSendChatMessage}
              />
            ) : currentNote ? (
              <NoteEditor
                key={currentNote.id}
                note={currentNote}
                onSave={handleSaveNote}
                onLinkClick={handleNavigateByTitle}
                onCreateNote={handleCreateNoteFromWiki}
                allNotes={allNotes}
                uploadImage={uploadImage}
                deleteImage={deleteImage}
                getImageUrl={getImageUrl}
                getImageBase64Src={getImageBase64Src}
                images={currentNote.images || []}
                onImagesChange={handleImagesChange}
              />
            ) : currentCollection ? (
              <CollectionItemsPanel
                collection={currentCollection}
                onAddLink={handleAddLink}
                onDeleteLink={handleDeleteLink}
              />
            ) : (
              <div className="workspace-empty">
                <div className="workspace-empty-icon">
                  <FileText size={25} />
                </div>
                <span className="workspace-eyebrow">UM LUGAR PARA PENSAR</span>
                <h2>Comece por uma ideia.</h2>
                <p>
                  Crie uma nota ou organize seu espaço com pastas. Tudo fica
                  disponível na navegação ao lado.
                </p>
                <div className="workspace-empty-actions">
                  <CreateNoteDialog
                    onCreate={handleCreateNote}
                    trigger={
                      <Button>
                        <FilePlus2 size={16} className="me-2" />
                        Criar nota
                      </Button>
                    }
                  />
                  <CreateFolderDialog
                    onCreate={handleCreateFolder}
                    trigger={
                      <Button variant="outline">
                        Criar pasta
                      </Button>
                    }
                  />
                </div>
              </div>
            )}
          </section>

          {currentNote && showConnections && (
            <aside className="connections-panel">
              <div className="connections-panel-heading">
                <div>
                  <span className="workspace-eyebrow">NOTA ATUAL</span>
                  <h2>Conexões</h2>
                </div>
                <button
                  type="button"
                  className="icon-button"
                  aria-label="Fechar conexões"
                  onClick={() => setShowConnections(false)}
                >
                  <X size={17} />
                </button>
              </div>
              <div className="connections-panel-body">
                {links.links.length > 0 && (
                  <section className="connection-group">
                    <h3>Links para</h3>
                    {links.links.map((link) => (
                      <button
                        type="button"
                        key={link.id}
                        className="connection-item"
                        onClick={() => handleSelectNote(link.id)}
                      >
                        <FileText size={15} />
                        <span>{link.title}</span>
                      </button>
                    ))}
                  </section>
                )}
                {links.backlinks.length > 0 && (
                  <section className="connection-group">
                    <h3>Referenciada por</h3>
                    {links.backlinks.map((link) => (
                      <button
                        type="button"
                        key={link.id}
                        className="connection-item"
                        onClick={() => handleSelectNote(link.id)}
                      >
                        <FileText size={15} />
                        <span>{link.title}</span>
                      </button>
                    ))}
                  </section>
                )}
                {links.links.length === 0 && links.backlinks.length === 0 && (
                  <p className="connection-empty">
                    Use <code>[[Título da nota]]</code> para conectar ideias.
                  </p>
                )}
              </div>
            </aside>
          )}
        </div>
      </main>

      {mobileConnectionsOpen && currentNote && (
        <MobileConnections
          links={links.links}
          backlinks={links.backlinks}
          onSelectNote={handleSelectNote}
          onClose={() => setMobileConnectionsOpen(false)}
        />
      )}
      <PWAInstallPrompt />
    </div>
  );
}
