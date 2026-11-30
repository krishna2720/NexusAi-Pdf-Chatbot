const RAW_API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
// Removes trailing slash if present
const API_URL = RAW_API_URL.replace(/\/+$/, "");

async function readErrorMessage(response) {
  let message = "Something went wrong. Please try again.";

  try {
    const errorData = await response.json();
    if (typeof errorData.detail === "string") {
      message = errorData.detail;
    }
  } catch (error) {
    // Fallback error message
  }

  return message;
}

export async function uploadPdf(file) {
  const formData = new FormData();
  formData.append("file", file); 
  let response;
  try {
    response = await fetch(`${API_URL}/upload`, {
      method: "POST",
      body: formData,
    });
  } catch (error) {
    throw new Error("Cannot reach the server. Is the backend running?");
  }

  if (!response.ok) {
    const message = await readErrorMessage(response);
    throw new Error(message);
  }

  const data = await response.json();
  return data;
}

export async function askQuestion(question) {
  let response;
  try {
    response = await fetch(`${API_URL}/ask`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: question }),
    });
  } catch (error) {
    throw new Error("Cannot reach the server. Is the backend running?");
  }

  if (!response.ok) {
    const message = await readErrorMessage(response);
    throw new Error(message);
  }

  const data = await response.json();
  return data;
}