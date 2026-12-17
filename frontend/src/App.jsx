
import { useState, useEffect, useCallback } from "react";
import API from "./api";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import "./App.css";

function App() {
  const [activeTab, setActiveTab] = useState("chat");

  // Documents
  const [files, setFiles] = useState([]);
  const [documents, setDocuments] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [uploadMessage, setUploadMessage] = useState("");
  const [loadingDocuments, setLoadingDocuments] = useState(false);
  const [documentError, setDocumentError] = useState("");
  const [deletingDocumentId, setDeletingDocumentId] = useState(null);
  const [deleteMessage, setDeleteMessage] = useState("");

  // Knowledge sources
  const [selectedDocumentIds, setSelectedDocumentIds] = useState([]);
  const [searchAllDocuments, setSearchAllDocuments] = useState(true);
  const [showKnowledgeSources, setShowKnowledgeSources] = useState(false);

  // Chat
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [asking, setAsking] = useState(false);

  // Conversation history
  const [conversations, setConversations] = useState([]);
  const [currentConversationId, setCurrentConversationId] = useState(null);
  const [loadingHistory, setLoadingHistory] = useState(false);
  const [deletingConversationId, setDeletingConversationId] = useState(null);

  // Fetch documents
  const fetchDocuments = useCallback(async () => {
    setLoadingDocuments(true);
    setDocumentError("");

    try {
      const response = await API.get("/documents");
      setDocuments(response.data);

      setSelectedDocumentIds((previous) =>
        previous.filter((id) =>
          response.data.some(
            (doc) => doc.id === id && doc.document_key != null
          )
        )
      );
    } catch (error) {
      console.error("Document loading error:", error);
      setDocumentError(
        error.response?.data?.detail || "Failed to load documents."
      );
    } finally {
      setLoadingDocuments(false);
    }
  }, []);

  // Fetch conversations
  const fetchConversations = useCallback(async () => {
    try {
      const response = await API.get("/conversations");
      setConversations(response.data);
      return response.data;
    } catch (error) {
      console.error("Conversation loading error:", error);
      return [];
    }
  }, []);

  // Load conversation
  const loadConversation = useCallback(async (conversationId) => {
    if (asking) return;

    setLoadingHistory(true);

    try {
      const response = await API.get(
        `/conversations/${conversationId}`
      );

      setCurrentConversationId(response.data.id);

      setMessages(
        response.data.messages.map((message) => ({
          id: message.id,
          role: message.role,
          text: message.content,
          sources: []
        }))
      );

      setShowKnowledgeSources(false);
      setActiveTab("chat");
    } catch (error) {
      console.error("Conversation loading error:", error);
      alert(
        error.response?.data?.detail ||
        "Failed to load conversation."
      );
    } finally {
      setLoadingHistory(false);
    }
  }, [asking]);

  // Initial loading
  useEffect(() => {
    fetchDocuments();
  }, [fetchDocuments]);

  // Initialize conversation history
  useEffect(() => {
    const initializeHistory = async () => {
      setLoadingHistory(true);

      try {
        const response = await API.get("/conversations");
        const history = response.data;

        setConversations(history);

        if (history.length > 0) {
          const latest = await API.get(
            `/conversations/${history[0].id}`
          );

          setCurrentConversationId(latest.data.id);

          setMessages(
            latest.data.messages.map((message) => ({
              id: message.id,
              role: message.role,
              text: message.content,
              sources: []
            }))
          );
        }
      } catch (error) {
        console.error("History initialization error:", error);
      } finally {
        setLoadingHistory(false);
      }
    };

    initializeHistory();
  }, []);

  // New conversation
  const handleNewChat = async () => {
    if (asking) return;

    try {
      const response = await API.post("/conversations");
      const newConversation = response.data;

      setConversations((previous) => [
        newConversation,
        ...previous
      ]);

      setCurrentConversationId(newConversation.id);
      setMessages([]);
      setQuestion("");
      setShowKnowledgeSources(false);
      setActiveTab("chat");
    } catch (error) {
      console.error("New chat error:", error);
      alert(
        error.response?.data?.detail ||
        "Failed to create a new chat."
      );
    }
  };

  // Delete conversation
  const handleDeleteConversation = async (conversationId) => {
    if (asking) return;

    if (!window.confirm("Delete this conversation permanently?")) {
      return;
    }

    setDeletingConversationId(conversationId);

    try {
      await API.delete(`/conversations/${conversationId}`);

      const remaining = conversations.filter(
        (conversation) => conversation.id !== conversationId
      );

      setConversations(remaining);

      if (currentConversationId === conversationId) {
        setCurrentConversationId(null);
        setMessages([]);

        if (remaining.length > 0) {
          await loadConversation(remaining[0].id);
        }
      }
    } catch (error) {
      console.error("Conversation deletion error:", error);
      alert(
        error.response?.data?.detail ||
        "Failed to delete conversation."
      );
    } finally {
      setDeletingConversationId(null);
    }
  };

  // Upload PDFs
  const handleUpload = async () => {
    if (!files.length) {
      setUploadMessage("Please select PDF files first.");
      return;
    }

    setUploading(true);
    setUploadMessage("");

    try {
      for (const file of files) {
        const formData = new FormData();
        formData.append("file", file);
        await API.post("/upload", formData);
      }

      setFiles([]);
      setUploadMessage("PDFs uploaded successfully!");
      await fetchDocuments();
    } catch (error) {
      setUploadMessage(
        error.response?.data?.detail || "PDF upload failed."
      );
      await fetchDocuments();
    } finally {
      setUploading(false);
    }
  };

  // Toggle individual document
  const toggleDocumentSelection = (documentId) => {
    setSearchAllDocuments(false);

    setSelectedDocumentIds((previous) =>
      previous.includes(documentId)
        ? previous.filter((id) => id !== documentId)
        : [...previous, documentId]
    );
  };

  // Select all eligible documents
  const selectAllDocuments = () => {
    const eligibleIds = documents
      .filter((doc) => doc.document_key != null)
      .map((doc) => doc.id);

    setSelectedDocumentIds(eligibleIds);
    setSearchAllDocuments(false);
  };

  // Clear selection
  const deselectAllDocuments = () => {
    setSelectedDocumentIds([]);
    setSearchAllDocuments(false);
  };

  // Delete document
  const handleDelete = async (doc) => {
    if (!window.confirm(
      `Delete "${doc.filename}" permanently?`
    )) return;

    setDeletingDocumentId(doc.id);
    setDeleteMessage("");
    setDocumentError("");

    try {
      await API.delete(`/documents/${doc.id}`);

      setSelectedDocumentIds((previous) =>
        previous.filter((id) => id !== doc.id)
      );

      setDeleteMessage(`${doc.filename} deleted successfully.`);
      await fetchDocuments();
    } catch (error) {
      console.error("Document deletion error:", error);
      setDocumentError(
        error.response?.data?.detail || "Failed to delete document."
      );
    } finally {
      setDeletingDocumentId(null);
    }
  };

  // Ask AI
  const handleAsk = async (e) => {
    e.preventDefault();

    const currentQuestion = question.trim();

    if (!currentQuestion || asking) return;

    if (!searchAllDocuments && selectedDocumentIds.length === 0) {
      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text: "Please select at least one document from Knowledge Sources."
        }
      ]);

      setShowKnowledgeSources(true);
      return;
    }

    setMessages((previous) => [
      ...previous,
      {
        role: "user",
        text: currentQuestion
      }
    ]);

    setQuestion("");
    setAsking(true);

    try {
      const response = await API.post("/ask", {
        question: currentQuestion,
        top_k: 5,
        document_ids: searchAllDocuments
          ? null
          : selectedDocumentIds,
        conversation_id: currentConversationId
      });

      if (response.data.conversation_id) {
        setCurrentConversationId(response.data.conversation_id);
      }

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text: response.data.answer,
          sources: response.data.sources || []
        }
      ]);

      await fetchConversations();
    } catch (error) {
      console.error("Question error:", error);

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text:
            error.response?.data?.detail ||
            "Failed to generate answer."
        }
      ]);
    } finally {
      setAsking(false);
    }
  };

  return (
    <div className="dashboard">

      {/* SIDEBAR */}
      <aside className="sidebar">

        <div className="brand">
          <span className="brand-icon">✦</span>
          <h2>StudyAI</h2>
        </div>

        <button
          className={activeTab === "chat" ? "nav-item active" : "nav-item"}
          onClick={() => setActiveTab("chat")}
        >
          <span>💬</span>
          AI Chat
        </button>

        <button
          className={activeTab === "documents" ? "nav-item active" : "nav-item"}
          onClick={() => {
            setShowKnowledgeSources(false);
            setActiveTab("documents");
          }}
        >
          <span>📚</span>
          My Documents
        </button>

        {/* CHAT HISTORY */}
        <div className="history-section">

          <div className="history-header">
            <h3>Chat History</h3>

            <button
              type="button"
              onClick={handleNewChat}
              disabled={asking}
            >
              + New
            </button>
          </div>

          <div className="history-list">

            {loadingHistory && conversations.length === 0 && (
              <p className="history-empty">Loading chats...</p>
            )}

            {conversations.length === 0 && !loadingHistory && (
              <p className="history-empty">
                No previous conversations.
              </p>
            )}

            {conversations.map((conversation) => (
              <div
                key={conversation.id}
                className={
                  currentConversationId === conversation.id
                    ? "history-item selected"
                    : "history-item"
                }
              >
                <button
                  type="button"
                  className="history-title"
                  onClick={() => loadConversation(conversation.id)}
                  disabled={asking || loadingHistory}
                  title={conversation.title}
                >
                  <span>💬</span>
                  <span>{conversation.title}</span>
                </button>

                <button
                  type="button"
                  className="history-delete"
                  onClick={() =>
                    handleDeleteConversation(conversation.id)
                  }
                  disabled={
                    asking ||
                    deletingConversationId === conversation.id
                  }
                >
                  {deletingConversationId === conversation.id
                    ? "..."
                    : "×"}
                </button>
              </div>
            ))}

          </div>
        </div>

        <div className="sidebar-bottom">
          <p>AI University Study Assistant</p>
          <span>Powered by Gemini</span>
        </div>

      </aside>

      {/* MAIN CONTENT */}
      <main className="main-content">

        <header className="topbar">
          <div>
            <h3>
              {activeTab === "chat"
                ? "AI Study Assistant"
                : "My Documents"}
            </h3>
            <p>Your personal academic learning space</p>
          </div>

          <div className="status">
            <span className="status-dot"></span>
            Backend connected
          </div>
        </header>

        {/* CHAT */}
        {activeTab === "chat" ? (

          <section className="chat-area">

            {messages.length === 0 ? (

              <div className="welcome">
                <div className="welcome-icon">✦</div>
                <h1>What would you like to learn today?</h1>
                <p>
                  Ask questions from your uploaded study
                  materials and get AI-powered explanations.
                </p>
              </div>

            ) : (

              <div className="messages">

                {messages.map((msg, index) => (
                  <div
                    key={msg.id || index}
                    className={`message ${msg.role}`}
                  >
                    {msg.role === "user" && <strong>You</strong>}

                    <div className="markdown-content">
                      <ReactMarkdown remarkPlugins={[remarkGfm]}>
                        {msg.text}
                      </ReactMarkdown>
                    </div>

                    {msg.sources?.length > 0 && (
                      <div className="sources">
                        <strong>Sources</strong>

                        {msg.sources.map((source, i) => (
                          <span
                            key={`${source.filename}-${source.page}-${i}`}
                          >
                            📄 {source.filename} · Page {source.page}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                ))}

              </div>
            )}

            {asking && (
              <p className="loading-text">
                StudyAI is thinking...
              </p>
            )}

            {/* CENTERED KNOWLEDGE SOURCES MODAL */}
            {showKnowledgeSources && (
              <div className="knowledge-modal-overlay">

                <button
                  type="button"
                  className="knowledge-popup-backdrop"
                  aria-label="Close knowledge sources"
                  onClick={() => setShowKnowledgeSources(false)}
                />

                <div
                  className="knowledge-source-popup"
                  role="dialog"
                  aria-modal="true"
                  aria-labelledby="knowledge-modal-title"
                >

                  <div className="knowledge-popup-header">
                    <div>
                      <h3 id="knowledge-modal-title">
                        Choose knowledge sources
                      </h3>
                      <p>
                        Select the documents StudyAI should use.
                      </p>
                    </div>

                    <button
                      type="button"
                      className="knowledge-popup-close"
                      onClick={() => setShowKnowledgeSources(false)}
                      aria-label="Close"
                    >
                      ×
                    </button>
                  </div>

                  {/* SEARCH ALL */}
                  <label className="knowledge-option search-all-option">
                    <input
                      type="checkbox"
                      checked={searchAllDocuments}
                      onChange={(e) => {
                        setSearchAllDocuments(e.target.checked);
                      }}
                    />

                    <span>
                      <strong>Search all documents</strong>
                      <small>
                        Use all uploaded study materials
                      </small>
                    </span>
                  </label>

                  {/* DOCUMENT ACTIONS */}
                  <div className="knowledge-popup-actions">

                    <button
                      type="button"
                      onClick={selectAllDocuments}
                    >
                      Select all
                    </button>

                    <button
                      type="button"
                      onClick={deselectAllDocuments}
                    >
                      Clear selection
                    </button>

                    <button
                      type="button"
                      onClick={fetchDocuments}
                      disabled={loadingDocuments}
                    >
                      {loadingDocuments ? "Loading..." : "Refresh"}
                    </button>

                  </div>

                  <div className="knowledge-list-heading">
                    <strong>Your documents</strong>
                    <span>{documents.length} uploaded</span>
                  </div>

                  {/* DOCUMENT LIST */}
                  <div className="knowledge-popup-list">

                    {loadingDocuments && documents.length === 0 && (
                      <p className="knowledge-empty">
                        Loading documents...
                      </p>
                    )}

                    {!loadingDocuments && documents.length === 0 && (
                      <p className="knowledge-empty">
                        No documents uploaded yet.
                      </p>
                    )}

                    {documents.map((doc) => {
                      const isLegacy = doc.document_key == null;

                      return (
                        <label
                          key={doc.id}
                          className="knowledge-option document-option"
                        >
                          <input
                            type="checkbox"
                            checked={
                              searchAllDocuments ||
                              (
                                !isLegacy &&
                                selectedDocumentIds.includes(doc.id)
                              )
                            }
                            disabled={isLegacy || searchAllDocuments}
                            onChange={() =>
                              toggleDocumentSelection(doc.id)
                            }
                          />

                          <span>
                            <strong>{doc.filename}</strong>
                            <small>
                              {doc.pages_extracted} pages
                              {" · "}
                              {doc.chunks_created} chunks
                              {" · "}
                              {isLegacy
                                ? "Legacy · Search all only"
                                : "Available for individual selection"}
                            </small>
                          </span>

                          {isLegacy && (
                            <span className="legacy-label">
                              Legacy
                            </span>
                          )}
                        </label>
                      );
                    })}

                  </div>

                  {documents.some(
                    (doc) => doc.document_key == null
                  ) && (
                    <p className="knowledge-warning">
                      Legacy documents cannot be selected individually.
                      Keep Search all enabled to include them.
                    </p>
                  )}

                  {!searchAllDocuments &&
                    selectedDocumentIds.length === 0 && (
                      <p className="knowledge-warning">
                        Select at least one eligible document to continue.
                      </p>
                    )}

                  <div className="knowledge-popup-footer">
                    <span>
                      {searchAllDocuments
                        ? "All documents will be searched"
                        : `${selectedDocumentIds.length} document(s) selected`}
                    </span>

                    <button
                      type="button"
                      className="knowledge-done-button"
                      onClick={() => setShowKnowledgeSources(false)}
                    >
                      Done
                    </button>
                  </div>

                </div>
              </div>
            )}

            {/* CHAT COMPOSER */}
            <form
              className="chat-input-area"
              onSubmit={handleAsk}
            >

              <textarea
                placeholder="Ask anything about your study materials..."
                rows="2"
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault();
                    e.currentTarget.form.requestSubmit();
                  }
                }}
              />

              <div className="composer-bottom">

                <button
                  type="button"
                  className="composer-source-trigger"
                  onClick={() =>
                    setShowKnowledgeSources((previous) => !previous)
                  }
                  aria-expanded={showKnowledgeSources}
                >
                  <span>▤</span>
                  Sources

                  <span className="composer-source-status">
                    {searchAllDocuments
                      ? "All documents"
                      : `${selectedDocumentIds.length} selected`}
                  </span>

                  <span>
                    {showKnowledgeSources ? "⌃" : "⌄"}
                  </span>
                </button>

                <button
                  type="submit"
                  className="send-button"
                  disabled={asking || !question.trim()}
                >
                  ↑
                </button>

              </div>
            </form>

            <p className="input-hint">
              Answers are generated using your selected study materials.
              Press Enter to send · Shift + Enter for a new line.
            </p>

          </section>

        ) : (

          /* DOCUMENT MANAGEMENT */
          <section className="documents-area">

            <div className="document-header">
              <h1>Your study materials</h1>
              <p>Upload and manage your PDF study materials.</p>
            </div>

            <div className="upload-box">

              <div className="upload-icon">↑</div>

              <h3>Upload PDF documents</h3>
              <p>Select one or multiple PDF files.</p>

              <input
                type="file"
                accept=".pdf,application/pdf"
                multiple
                onChange={(e) => {
                  setFiles(Array.from(e.target.files || []));
                  setUploadMessage("");
                }}
              />

              {files.length > 0 && (
                <p>{files.length} file(s) selected</p>
              )}

              <button
                className="upload-button"
                onClick={handleUpload}
                disabled={uploading}
              >
                {uploading ? "Uploading..." : "Upload PDFs"}
              </button>

              {uploadMessage && (
                <p className="upload-message">{uploadMessage}</p>
              )}

            </div>

            <div className="document-list">

              <div className="document-list-header">
                <h2>Uploaded documents</h2>

                <button
                  type="button"
                  onClick={fetchDocuments}
                  disabled={loadingDocuments}
                >
                  {loadingDocuments ? "Refreshing..." : "↻ Refresh"}
                </button>
              </div>

              {deleteMessage && (
                <p className="upload-message">{deleteMessage}</p>
              )}

              {documentError && (
                <p className="upload-message">{documentError}</p>
              )}

              {loadingDocuments && documents.length === 0 ? (
                <p>Loading documents...</p>
              ) : documents.length > 0 ? (

                documents.map((doc) => (
                  <div className="document-item" key={doc.id}>
                    <span>📄</span>

                    <div>
                      <strong>{doc.filename}</strong>

                      <p>
                        {doc.pages_extracted} pages
                        {" · "}
                        {doc.chunks_created} chunks
                      </p>

                      <p>
                        Uploaded:{" "}
                        {new Date(doc.uploaded_at).toLocaleString()}
                      </p>

                      {doc.document_key == null && (
                        <p className="selection-note">
                          Legacy document — available through Search all.
                        </p>
                      )}
                    </div>

                    <button
                      type="button"
                      className="delete-button"
                      onClick={() => handleDelete(doc)}
                      disabled={
                        deletingDocumentId !== null ||
                        doc.document_key == null
                      }
                    >
                      {deletingDocumentId === doc.id
                        ? "Deleting..."
                        : "Delete"}
                    </button>
                  </div>
                ))

              ) : (
                <p>No documents uploaded yet.</p>
              )}

            </div>

          </section>
        )}

      </main>
    </div>
  );
}

export default App;
