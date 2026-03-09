import React from "react";

type BankerListItem = {
  id: string;
  name: string;
  firm: string;
  lastInteraction: string;
  reason: string;
  latestSignalTitle: string;
  tags: string[];
};

type Props = {
  bankers: BankerListItem[];
  selectedId: string;
  onSelect: (id: string) => void;
};

export const BankerList: React.FC<Props> = ({ bankers, selectedId, onSelect }) => {
  return (
    <div className="banker-list">
      {bankers.map((banker) => {
        const isSelected = banker.id === selectedId;
        return (
          <button
            key={banker.id}
            className={`banker-card ${isSelected ? "banker-card--selected" : ""}`}
            onClick={() => onSelect(banker.id)}
          >
            <div className="banker-card-main">
              <div>
                <div className="banker-name">{banker.name}</div>
                <div className="banker-firm">{banker.firm}</div>
              </div>
              <div className="banker-last-interaction">{banker.lastInteraction}</div>
            </div>
            <div className="banker-meta">
              <div className="banker-reason">{banker.reason}</div>
              <div className="banker-tags">
                {banker.tags.map((tag) => (
                  <span key={tag} className="tag-pill">
                    {tag}
                  </span>
                ))}
              </div>
            </div>
          </button>
        );
      })}
    </div>
  );
};

