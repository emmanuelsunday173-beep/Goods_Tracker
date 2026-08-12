document.addEventListener('DOMContentLoaded', function () {
  const toggle = document.getElementById('chat-toggle');
  const panel = document.getElementById('chat-panel');
  const closeBtn = document.getElementById('chat-close');
  const form = document.getElementById('chat-form');
  const input = document.getElementById('chat-input');
  const messages = document.getElementById('chat-messages');

  toggle.addEventListener('click', () => panel.classList.toggle('hidden'));
  closeBtn.addEventListener('click', () => panel.classList.add('hidden'));

  function addMessage(text, sender) {
    const div = document.createElement('div');
    div.className = 'chat-msg ' + sender;
    div.textContent = text;
    messages.appendChild(div);
    messages.scrollTop = messages.scrollHeight;
  }

  addMessage("Hi! Ask me about any of your orders or complaints — e.g. \"Where is TRK-AB12CD34?\"", 'bot');

  form.addEventListener('submit', async function (e) {
    e.preventDefault();
    const text = input.value.trim();
    if (!text) return;
    addMessage(text, 'user');
    input.value = '';

    const thinkingDiv = document.createElement('div');
    thinkingDiv.className = 'chat-msg bot';
    thinkingDiv.textContent = '…';
    messages.appendChild(thinkingDiv);
    messages.scrollTop = messages.scrollHeight;

    const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;

    try {
      const res = await fetch('/chatbot/ask/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': csrfToken,
        },
        body: JSON.stringify({ message: text }),
      });
      const data = await res.json();
      thinkingDiv.textContent = data.reply || "Sorry, I couldn't process that.";
    } catch (err) {
      thinkingDiv.textContent = "Something went wrong reaching the assistant. Please try again.";
    }
  });
});
