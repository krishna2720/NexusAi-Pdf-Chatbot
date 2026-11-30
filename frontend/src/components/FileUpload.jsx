import { useState } from "react";
import { uploadPdf } from "../services/api";

function FileUpload({ onUploadSuccess }) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [statusMessage, setStatusMessage] = useState("");
  const [errorMessage, setErrorMessage] = useState("");

  function handleFileChange(event) {
    const file = event.target.files[0];
    setSelectedFile(file);
    setStatusMessage("");
    setErrorMessage("");
  }

  async function handleUploadClick() {
    if (!selectedFile) {
      setErrorMessage("Please select a PDF first.");
      return;
    }

    setIsUploading(true);
    setStatusMessage("");
    setErrorMessage("");

    try {
      const data = await uploadPdf(selectedFile);
      setStatusMessage(data.message);
      onUploadSuccess(data.filename);
    } catch (error) {
      setErrorMessage(error.message);
    }

    setIsUploading(false);
  }

  return (
    <div className="card">
      <h2>📄 Upload PDF</h2>

      <input
        type="file"
        accept="application/pdf"
        onChange={handleFileChange}
      />

      {selectedFile && (
        <p className="hint-text">
          Selected: <strong>{selectedFile.name}</strong>
        </p>
      )}

      <button
        onClick={handleUploadClick}
        disabled={isUploading}
      >
        {isUploading ? "Uploading..." : "Upload PDF"}
      </button>

      {statusMessage && (
        <p className="success-text">{statusMessage}</p>
      )}

      {errorMessage && (
        <p className="error-text">{errorMessage}</p>
      )}
    </div>
  );
}

export default FileUpload;