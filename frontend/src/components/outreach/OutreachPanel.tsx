import React from "react";

type BankerSummary = {
  id: string;
  name: string;
  firm: string;
  lastInteraction: string;
  reason: string;
  latestSignalTitle: string;
  tags: string[];
};

type Props = {
  banker: BankerSummary;
  outreachDraft: string;
};

export const OutreachPanel: React.FC<Props> = ({ banker, outreachDraft }) => {
  const [draft, setDraft] = React.useState(outreachDraft);

  React.useEffect(() => {
    setDraft(outreachDraft);
  }, [outreachDraft]);

  return (
    <div className="outreach-panel">
      <header className="outreach-header">
        <div>
          <h2>Outreach draft</h2>
          <p>
            Generated context for <strong>{banker.name}</strong> at <strong>{banker.firm}</strong>.
          </p>
        </div>
        <div className="outreach-metadata">
          <div className="outreach-chip">Reason: {banker.reason}</div>
          <div className="outreach-chip">Latest signal: {banker.latestSignalTitle}</div>
        </div>
      </header>

      <section className="outreach-context">
        <h3>Context</h3>
        <ul>
          <li>Last interaction: {banker.lastInteraction}</li>
          <li>Coverage: {banker.tags.join(", ")}</li>
        </ul>
      </section>

      <section className="outreach-editor">
        <h3>Draft email</h3>
        <textarea
          className="outreach-textarea"
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
        />
      </section>

      <footer className="outreach-footer">
        <button
          className="btn btn-secondary"
          type="button"
        >
          Copy to clipboard
        </button>
        <button
          className="btn btn-primary"
          type="button"
        >
          Mark as sent
        </button>
      </footer>
    </div>
  );
};

