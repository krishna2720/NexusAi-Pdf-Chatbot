function Message({ role, text, pages }) {
  let bubbleClass = "message bot-message";

  if (role === "user") {
    bubbleClass = "message user-message";
  }

  if (role === "error") {
    bubbleClass = "message error-message";
  }

  return (
    <div className={bubbleClass}>
      <p>{text}</p>

      {pages?.length > 0 && (
        <small className="source-text">
          📄 Source: Page {pages.join(", ")}
        </small>
      )}
    </div>
  );
}

export default Message;