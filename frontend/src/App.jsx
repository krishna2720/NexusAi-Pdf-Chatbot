import { useState } from "react";
import FileUpload from "./components/FileUpload";
import ChatBox from "./components/ChatBox";

function App() {
  const [uploadedFilename, setUploadedFilename] = useState(null);

  function handleUploadSuccess(filename) {
    setUploadedFilename(filename);
  }

  const pdfReady = uploadedFilename !== null;

  return (
    <div className="app">
      <header className="hero">
        <h1 className="logo">NexusChat PDF</h1>

        <p className="subtitle">
          Chat with your PDF using AI.
          <br />
          Get answers only from the uploaded document.
        </p>

        {pdfReady && (
          <div className="current-file">
            📄 {uploadedFilename}
          </div>
        )}
      </header>

      <div className="app-content">
        <FileUpload onUploadSuccess={handleUploadSuccess} />

        <ChatBox
          key={uploadedFilename}
          pdfReady={pdfReady}
        />
      </div>
    </div>
  );
}

export default App;