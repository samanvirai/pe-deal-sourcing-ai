import React from "react";
import { BankerList } from "./bankers/BankerList";
import { OutreachPanel } from "./outreach/OutreachPanel";

export const Dashboard: React.FC = () => {
  // NOTE: In line with the project rule, we intentionally do not
  // call Apollo Client directly here. Once generated GraphQL hooks
  // (e.g. useRecommendedBankersQuery from ../generated/graphql) exist,
  // the data wiring should be moved into this component.

  // For now we use stub data to illustrate the UX.
  const [selectedBankerId, setSelectedBankerId] = React.useState<string | null>("1");

  const stubBankers = [
    {
      id: "1",
      name: "Alex Johnson",
      firm: "Evercore",
      lastInteraction: "120 days ago",
      reason: "no interaction in ~120 days, 1 recent signal",
      latestSignalTitle: "Sell-side mandate in software",
      tags: ["Software", "US", "Mid-market"]
    },
    {
      id: "2",
      name: "Maria Chen",
      firm: "Goldman Sachs",
      lastInteraction: "45 days ago",
      reason: "no interaction in ~45 days",
      latestSignalTitle: "Article: Reshaping infra deals",
      tags: ["Infrastructure", "Global"]
    }
  ];

  const selected = stubBankers.find((b) => b.id === selectedBankerId) ?? stubBankers[0];

  const stubDraft = `Hi ${selected.name.split(" ")[0]},

I saw the recent ${selected.latestSignalTitle} and thought it could be a good moment to reconnect with you and the team at ${selected.firm}. We're actively looking at new opportunities in your coverage universe and would love to stay close to what you're seeing in the market.

It looks like we last spoke a few months ago, so this felt like a good time to check in.

If you have a few minutes over the next couple of weeks, we’d welcome a quick call or an email with anything that might be relevant.

Best regards,
[Your Name]`;

  return (
    <div className="dashboard">
      <section className="dashboard-left">
        <div className="section-header">
          <h2>Recommended bankers</h2>
          <p>Prioritized by recency of touchpoints and fresh signals.</p>
        </div>
        <BankerList
          bankers={stubBankers}
          selectedId={selected.id}
          onSelect={(id) => setSelectedBankerId(id)}
        />
      </section>
      <section className="dashboard-right">
        <OutreachPanel
          banker={selected}
          outreachDraft={stubDraft}
        />
      </section>
    </div>
  );
};

