import React, { useEffect, useMemo, useState } from "react";
import {
  Area, Bar, BarChart, CartesianGrid, ComposedChart, Legend, Line,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";

const DEFAULT_FORM = {
  region: "Bamako",
  capacity_kw: 20,
  panel_type: "Monocristallin",
  tilt: 25,
  azimuth: 0,
  losses: 8,
};

const fmt = (value, digits = 1) =>
  Number(value ?? 0).toLocaleString("fr-FR", { minimumFractionDigits: digits, maximumFractionDigits: digits });

function Card({ title, value, unit, icon, tone = "" }) {
  return (
    <div className={`card ${tone}`}>
      <div className="card-head"><span>{icon}</span><span>{title}</span></div>
      <div className="card-value">{value}<small> {unit}</small></div>
    </div>
  );
}

function TabButton({ active, label, onClick }) {
  return <button className={`tab ${active ? "active" : ""}`} onClick={onClick}>{label}</button>;
}

export default function App() {
  const [tab, setTab] = useState("prevision");
  const [form, setForm] = useState(DEFAULT_FORM);
  const [regions, setRegions] = useState([]);
  const [panels, setPanels] = useState([]);
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [online, setOnline] = useState(navigator.onLine);
  const [installPrompt, setInstallPrompt] = useState(null);
  const [actualText, setActualText] = useState("");
  const [comparison, setComparison] = useState(null);

  useEffect(() => {
    const on = () => setOnline(true);
    const off = () => setOnline(false);
    window.addEventListener("online", on);
    window.addEventListener("offline", off);
    window.addEventListener("beforeinstallprompt", (event) => {
      event.preventDefault();
      setInstallPrompt(event);
    });
    Promise.all([
      fetch("/api/energy/regions").then((r) => r.json()),
      fetch("/api/energy/panels").then((r) => r.json()),
    ]).then(([r, p]) => {
      setRegions(Array.isArray(r) ? r : []);
      setPanels(Array.isArray(p) ? p : []);
    }).catch(() => {});
    forecast(DEFAULT_FORM);
    return () => {
      window.removeEventListener("online", on);
      window.removeEventListener("offline", off);
    };
  }, []);

  async function forecast(payload = form) {
    setLoading(true);
    setError("");
    try {
      const response = await fetch("/api/energy/forecast", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!response.ok) throw new Error("Le service de prévision est momentanément indisponible.");
      const result = await response.json();
      setData(result);
      setComparison(null);
      setActualText("");
    } catch (err) {
      setError(err.message || "Erreur de connexion au service.");
    } finally {
      setLoading(false);
    }
  }

  async function compare() {
    if (!data) return;
    const values = actualText.split(/[;,]/).map((s) => Number(s.trim().replace(",", ".")))
      .filter((n) => Number.isFinite(n));
    if (!values.length) {
      setError("Saisis au moins une valeur réelle (kW).");
      return;
    }
    setError("");
    try {
      const response = await fetch("/api/energy/compare", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          forecast_kw: data.hours.map((h) => h.forecast_kw),
          actual_kw: Array.from({ length: data.hours.length }, (_, i) => values[i % values.length]),
        }),
      });
      if (!response.ok) throw new Error("Les valeurs saisies sont invalides.");
      setComparison(await response.json());
    } catch (err) {
      setError(err.message);
    }
  }

  const chartData = useMemo(() => (data?.hours || []).map((h) => ({
    heure: h.time.slice(0, 2),
    Prévision: h.forecast_kw,
    Physique: h.physics_kw,
    Irradiance: h.irradiance_wm2,
    Température: h.temperature_c,
  })), [data]);

  const compareData = useMemo(() => (comparison?.hours || []).map((h) => ({
    heure: h.hour.slice(0, 2),
    Prévu: h.forecast_kw,
    Réel: h.actual_kw,
  })), [comparison]);

  const update = (key, value) => setForm((old) => ({ ...old, [key]: value }));

  return (
    <div className="app">
      <header className="hero">
        <div className="hero-inner">
          <div className="brand">
            <div className="logo">☀</div>
            <div>
              <h1>SAHEL-ENERGY <span>AI</span></h1>
              <p>Prévision intelligente de la production solaire au Mali</p>
            </div>
          </div>
          <div className="hero-actions">
            <span className={`status ${online ? "ok" : "off"}`}>{online ? "● En ligne" : "● Hors ligne"}</span>
            <a className="ghost-btn" href="https://github.com/mamadoukolykeita-arch/sahel-energy-ai" target="_blank" rel="noreferrer">Code source</a>
            {installPrompt && <button className="ghost-btn" onClick={() => { installPrompt.prompt(); setInstallPrompt(null); }}>Installer l’app</button>}
          </div>
        </div>
      </header>

      <main className="main">
        <section className="panel form-panel">
          <div className="panel-title"><span className="step">1</span> Configure ton installation</div>
          <div className="form-grid">
            <label>Ville
              <select value={form.region} onChange={(e) => update("region", e.target.value)}>
                {(regions.length ? regions : ["Bamako", "Sikasso", "Ségou", "Koulikoro", "Kayes", "Mopti", "Tombouctou", "Gao", "Kidal", "Ménaka"]).map((r) => <option key={r}>{r}</option>)}
              </select>
            </label>
            <label>Puissance (kWc)
              <input type="number" min="0.5" max="500" step="0.5" value={form.capacity_kw} onChange={(e) => update("capacity_kw", Number(e.target.value))} />
            </label>
            <label>Type de panneaux
              <select value={form.panel_type} onChange={(e) => update("panel_type", e.target.value)}>
                {(panels.length ? panels.map((p) => p.name) : ["Monocristallin", "Polycristallin", "Thin-film"]).map((p) => <option key={p}>{p}</option>)}
              </select>
            </label>
            <label>Inclinaison (°)
              <input type="number" min="0" max="60" value={form.tilt} onChange={(e) => update("tilt", Number(e.target.value))} />
            </label>
            <label>Orientation (°)
              <input type="number" min="-90" max="90" value={form.azimuth} onChange={(e) => update("azimuth", Number(e.target.value))} />
              <small>0 = Sud, −90 = Est, +90 = Ouest</small>
            </label>
            <label>Pertes système (%)
              <input type="number" min="0" max="25" value={form.losses} onChange={(e) => update("losses", Number(e.target.value))} />
            </label>
          </div>
          <button className="primary-btn" onClick={() => forecast()} disabled={loading}>
            {loading ? "Calcul en cours…" : "Prévoir la production de demain →"}
          </button>
          {error && <p className="error">{error}</p>}
        </section>

        <nav className="tabs">
          <TabButton active={tab === "prevision"} label="📈 Prévision" onClick={() => setTab("prevision")} />
          <TabButton active={tab === "comparaison"} label="🔍 Comparaison" onClick={() => setTab("comparaison")} />
          <TabButton active={tab === "apropos"} label="ℹ️ À propos" onClick={() => setTab("apropos")} />
        </nav>

        {tab === "prevision" && data && (
          <>
            <section className="cards">
              <Card icon="⚡" title="Énergie totale estimée" value={fmt(data.daily_energy_kwh)} unit="kWh" tone="sun" />
              <Card icon="📈" title="Pic de production" value={fmt(data.peak_kw)} unit="kW" tone="blue" />
              <Card icon="🕐" title="Heure du pic" value={data.peak_hour} unit="" tone="green" />
              <Card icon="🌤️" title="Source météo" value={data.source_meteo.includes("réelles") ? "Temps réel" : "Simulation"} unit="" tone="amber" />
            </section>

            <section className="panel">
              <div className="panel-title"><span className="step">2</span> Production prévue pour le {data.site.date}</div>
              <p className="hint">Production (kW), irradiance (W/m²) et température (°C) heure par heure.</p>
              <div className="chart">
                <ResponsiveContainer width="100%" height={320}>
                  <ComposedChart data={chartData} margin={{ top: 10, right: 12, left: -10, bottom: 0 }}>
                    <defs>
                      <linearGradient id="sunFill" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stopColor="#f6a623" stopOpacity={0.7} />
                        <stop offset="100%" stopColor="#f6a623" stopOpacity={0.05} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e4e9f0" />
                    <XAxis dataKey="heure" tickFormatter={(v) => `${v}h`} />
                    <YAxis yAxisId="left" />
                    <YAxis yAxisId="right" orientation="right" hide />
                    <Tooltip formatter={(v, n) => [fmt(v), n]} labelFormatter={(v) => `${v}h00`} />
                    <Legend />
                    <Area yAxisId="left" type="monotone" dataKey="Prévision" stroke="#e8871a" fill="url(#sunFill)" strokeWidth={3} />
                    <Line yAxisId="left" type="monotone" dataKey="Physique" stroke="#2a6f97" dot={false} strokeDasharray="5 4" />
                    <Line yAxisId="right" type="monotone" dataKey="Irradiance" stroke="#8e44ad" dot={false} hide />
                    <Line yAxisId="right" type="monotone" dataKey="Température" stroke="#d9534f" dot={false} />
                  </ComposedChart>
                </ResponsiveContainer>
              </div>
            </section>

            <div className="two-cols">
              <section className="panel">
                <div className="panel-title">⚠️ Périodes à risque de baisse</div>
                {data.risk_periods.length === 0 ? (
                  <p className="hint">Aucune baisse significative attendue demain. Bonne production prévue ☀️</p>
                ) : (
                  <div className="risk-list">
                    {data.risk_periods.map((risk, i) => (
                      <div className="risk" key={i}>
                        <span className="dot">●</span>
                        <div><strong>{risk.start} – {risk.end}</strong><p>{risk.reason}</p></div>
                        <span className="loss">−{fmt(risk.loss_percent)} %</span>
                      </div>
                    ))}
                  </div>
                )}
              </section>
              <section className="panel">
                <div className="panel-title">🌡️ Influence du climat</div>
                <div className="influence">
                  <div className="influence-item">
                    <div className="inf-head"><span>Température cellule</span><strong>{fmt(data.influence.temperature.valeur_c)} °C</strong></div>
                    <div className="bar"><span style={{ width: `${Math.min(100, data.influence.temperature.valeur_c)}%`, background: "#d9534f" }} /></div>
                    <small>Perte estimée : {fmt(data.influence.temperature.perte_kw, 2)} kW en moyenne</small>
                  </div>
                  <div className="influence-item">
                    <div className="inf-head"><span>Irradiance moyenne</span><strong>{fmt(data.influence.ensoleillement.valeur_wm2, 0)} W/m²</strong></div>
                    <div className="bar"><span style={{ width: `${Math.min(100, data.influence.ensoleillement.valeur_wm2 / 10)}%`, background: "#f6a623" }} /></div>
                    <small>Gain estimé : +{fmt(data.influence.ensoleillement.gain_kw, 2)} kW</small>
                  </div>
                  <p className="hint">{data.influence.temperature.commentaire}</p>
                </div>
              </section>
            </div>

            <section className="panel">
              <div className="panel-title">📋 Détail horaire</div>
              <div className="table-wrap">
                <table>
                  <thead><tr><th>Heure</th><th>Irradiance</th><th>Temp.</th><th>Nuages</th><th>Physique</th><th>IA</th><th>Prévu</th></tr></thead>
                  <tbody>
                    {data.hours.map((h, i) => (
                      <tr key={i} className={h.forecast_kw === 0 ? "night" : ""}>
                        <td>{h.time}</td><td>{fmt(h.irradiance_wm2, 0)} W/m²</td><td>{fmt(h.temperature_c)} °C</td>
                        <td>{h.cloud_cover} %</td><td>{fmt(h.physics_kw, 2)} kW</td><td>{fmt(h.model_kw, 2)} kW</td>
                        <td><strong>{fmt(h.forecast_kw, 2)} kW</strong></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          </>
        )}

        {tab === "comparaison" && (
          <section className="panel">
            <div className="panel-title"><span className="step">3</span> Comparer prévision et production réelle</div>
            <p className="hint">Saisis les valeurs réelles mesurées (kW), séparées par des virgules. Exemple : 0,0,0,0,2.1,5.4,8.2…</p>
            <textarea rows={4} value={actualText} onChange={(e) => setActualText(e.target.value)}
              placeholder="0, 0, 0, 0, 1.2, 4.5, 7.8, 9.1, 10.2, 9.8, 8.4, 6.1, 3.2, 0.8, 0, 0…" />
            <div className="btn-row">
              <button className="primary-btn" onClick={compare} disabled={!data}>Comparer</button>
              {data && <button className="ghost-btn" onClick={() => setActualText(data.hours.map((h) => fmt(h.forecast_kw * (0.9 + 0.2 * Math.random()), 1).replace(",", ".")).join(", "))}>Générer un exemple</button>}
            </div>
            {comparison && (
              <>
                <div className="cards">
                  <Card icon="📏" title="Erreur moyenne (MAE)" value={fmt(comparison.mae_kw, 2)} unit="kW" />
                  <Card icon="📐" title="Erreur quadratique (RMSE)" value={fmt(comparison.rmse_kw, 2)} unit="kW" />
                  <Card icon="🎯" title="Erreur relative (MAPE)" value={fmt(comparison.mape_percent)} unit="%" tone="sun" />
                  <Card icon="⚡" title="Énergie réelle" value={fmt(comparison.energy_actual_kwh)} unit="kWh" tone="green" />
                </div>
                <div className="chart">
                  <ResponsiveContainer width="100%" height={300}>
                    <ComposedChart data={compareData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e4e9f0" />
                      <XAxis dataKey="heure" tickFormatter={(v) => `${v}h`} />
                      <YAxis />
                      <Tooltip formatter={(v) => `${fmt(v, 2)} kW`} />
                      <Legend />
                      <Bar dataKey="Prévu" fill="#f6a623" radius={[4, 4, 0, 0]} />
                      <Bar dataKey="Réel" fill="#2a6f97" radius={[4, 4, 0, 0]} />
                    </ComposedChart>
                  </ResponsiveContainer>
                </div>
              </>
            )}
          </section>
        )}

        {tab === "apropos" && (
          <section className="panel about">
            <div className="panel-title">À propos de SAHEL-ENERGY AI</div>
            <p>Plateforme de prévision de production photovoltaïque développée pour le Mali. Elle combine un modèle physique du module solaire et un modèle d’apprentissage automatique entraîné sur des simulations.</p>
            <div className="cards">
              <Card icon="🧠" title="Algorithme" value={data?.model.algorithm || "Gradient Boosting"} unit="" />
              <Card icon="🎯" title="Qualité (R²)" value={data?.model.r2 ?? "—"} unit="" tone="green" />
              <Card icon="📊" title="Échantillons" value={data?.model.samples ?? "—"} unit="" tone="blue" />
              <Card icon="⚖️" title="Pondération" value="60 / 40" unit="% physique / IA" tone="amber" />
            </div>
            <h3>Comment ça marche ?</h3>
            <ul>
              <li><strong>Météo :</strong> Open-Meteo fournit température, nuages et irradiance pour demain (gratuit, sans clé).</li>
              <li><strong>Physique :</strong> position du soleil, irradiance sur panneau incliné et correction de température de cellule.</li>
              <li><strong>IA :</strong> Gradient Boosting entraîné sur 5 000 simulations couvrant 10 villes et 3 technologies.</li>
              <li><strong>Repli :</strong> si Open-Meteo est indisponible, une météo simulée garde l’application utilisable.</li>
            </ul>
            <p className="hint">Limite : sans relevés de production réels, les indicateurs de qualité sont calculés sur simulation. Brancher des compteurs permettra de recalibrer le modèle.</p>
            <h3>Liens utiles</h3>
            <div className="links">
              <a href="https://github.com/mamadoukolykeita-arch/sahel-energy-ai" target="_blank" rel="noreferrer">📦 Code source</a>
              <a href="https://github.com/mamadoukolykeita-arch/mali-ia-apps/releases/latest" target="_blank" rel="noreferrer">📱 Application installable</a>
              <a href="https://sahel-therm-ai.onrender.com" target="_blank" rel="noreferrer">🌡️ SAHEL-THERM AI</a>
              <a href="https://maliagri-ai.onrender.com" target="_blank" rel="noreferrer">🌾 MaliAgri AI</a>
            </div>
          </section>
        )}
      </main>

      <footer>SAHEL-ENERGY AI · Données météo : Open-Meteo (CC-BY 4.0) · Fait au Mali 🇲🇱</footer>
    </div>
  );
}
