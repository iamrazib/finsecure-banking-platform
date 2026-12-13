import { Construction } from "lucide-react";

interface ModulePlaceholderProps {
  title: string;
  description: string;
}

export default function ModulePlaceholder({
  title,
  description,
}: ModulePlaceholderProps) {

  return (
    <section>

      <div className="workspace-heading">

        <h1>{title}</h1>

        <p>{description}</p>

      </div>

      <div className="info-card">

        <div className="empty-chart">

          <Construction size={46} />

          <h3>Module under development</h3>

          <p>
            This module is included in the
            FinSecure development roadmap.
            Its business functionality will be
            integrated in a subsequent phase.
          </p>

        </div>

      </div>

    </section>
  );
}