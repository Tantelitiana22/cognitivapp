'use client';

import { useMemo, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? '/api';

export default function Home() {
  const [message, setMessage] = useState('');
  const [context, setContext] = useState('');
  const [response, setResponse] = useState('');
  const [status, setStatus] = useState('');

  const [title, setTitle] = useState('Cognitiva Output');
  const [content, setContent] = useState('');
  const [format, setFormat] = useState<'markdown' | 'pdf'>('markdown');
  const [email, setEmail] = useState('');
  const [emailSubject, setEmailSubject] = useState('');
  const [emailBody, setEmailBody] = useState('');
  const [publishStatus, setPublishStatus] = useState('');

  const parsedContext = useMemo(() => {
    if (!context.trim()) return undefined;
    try {
      return JSON.parse(context);
    } catch {
      return null;
    }
  }, [context]);

  const handleMessage = async () => {
    setStatus('Sending to LangGraph...');
    setResponse('');

    if (parsedContext === null) {
      setStatus('Context must be valid JSON.');
      return;
    }

    const res = await fetch(`${API_BASE}/message`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, context: parsedContext }),
    });

    if (!res.ok) {
      setStatus('Request failed.');
      return;
    }

    const data = await res.json();
    setResponse(data.response ?? '');
    setContent(data.response ?? '');
    setStatus('Response received.');
  };

  const handlePublish = async () => {
    setPublishStatus('Publishing...');

    const res = await fetch(`${API_BASE}/publish`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title,
        content,
        format,
        email: email.trim() ? email : null,
        email_subject: emailSubject.trim() ? emailSubject : null,
        email_body: emailBody.trim() ? emailBody : null,
      }),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      setPublishStatus(err.detail ?? 'Publish failed.');
      return;
    }

    const data = await res.json();
    setPublishStatus(`Saved ${data.format} to ${data.path}.`);
  };

  return (
    <main>
      <section className="hero">
        <h1>Cognitiva Studio</h1>
        <p>
          Orchestrate LangGraph + MCP conversations, publish outputs as markdown or
          PDF, and ship them by email when needed.
        </p>
      </section>

      <section className="grid">
        <div className="card">
          <h2>1. Message</h2>
          <div className="field">
            <label htmlFor="message">User Message</label>
            <textarea
              id="message"
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              placeholder="Ask Cognitiva to draft something..."
            />
          </div>
          <div className="field">
            <label htmlFor="context">Context (optional JSON)</label>
            <textarea
              id="context"
              value={context}
              onChange={(event) => setContext(event.target.value)}
              placeholder='{"audience":"marketing"}'
            />
          </div>
          <button onClick={handleMessage}>Run Graph</button>
          {status && <div className="status">{status}</div>}
          {response && (
            <div className="response-container">
              <h3>Response</h3>
              <div className="response-markdown">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {response}
                </ReactMarkdown>
              </div>
            </div>
          )}
        </div>

        <div className="card">
          <h2>2. Publish</h2>
          <div className="field">
            <label htmlFor="title">Title</label>
            <input
              id="title"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
            />
          </div>
          <div className="field">
            <label htmlFor="content">Content</label>
            <textarea
              id="content"
              value={content}
              onChange={(event) => setContent(event.target.value)}
              placeholder="The markdown to publish"
            />
          </div>
          <div className="field">
            <label htmlFor="format">Format</label>
            <select
              id="format"
              value={format}
              onChange={(event) =>
                setFormat(event.target.value as 'markdown' | 'pdf')
              }
            >
              <option value="markdown">Markdown</option>
              <option value="pdf">PDF</option>
            </select>
          </div>
          <div className="field">
            <label htmlFor="email">Email (optional)</label>
            <input
              id="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="you@example.com"
            />
          </div>
          <div className="field">
            <label htmlFor="emailSubject">Email Subject</label>
            <input
              id="emailSubject"
              value={emailSubject}
              onChange={(event) => setEmailSubject(event.target.value)}
              placeholder="Cognitiva delivery"
            />
          </div>
          <div className="field">
            <label htmlFor="emailBody">Email Body</label>
            <textarea
              id="emailBody"
              value={emailBody}
              onChange={(event) => setEmailBody(event.target.value)}
              placeholder="Here is your document."
            />
          </div>
          <button className="secondary" onClick={handlePublish}>
            Publish
          </button>
          {publishStatus && <div className="status">{publishStatus}</div>}
        </div>
      </section>
    </main>
  );
}
