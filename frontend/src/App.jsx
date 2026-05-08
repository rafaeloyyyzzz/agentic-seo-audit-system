import { useState } from 'react'
import axios from 'axios'

const CONTENT_GAP_LABELS = {
  missing_service_pages: 'Missing Service Pages',
  missing_location_pages: 'Missing Location Pages',
  missing_faq_topics: 'Missing FAQ Topics',
  missing_supporting_blog_topics: 'Missing Supporting Blog Topics',
  weak_or_thin_content_areas: 'Weak or Thin Content Areas',
  competitor_content_themes: 'Competitor Content Themes',
}

const ROADMAP_LABELS = {
  immediate_fixes: 'Immediate Fixes',
  technical_fixes: 'Technical Fixes',
  content_opportunities: 'Content Opportunities',
  internal_linking_recommendations: 'Internal Linking Recommendations',
  next_30_days: 'Next 30 Days',
}

function parseLines(value) {
  return value
    .split('\n')
    .map((item) => item.trim())
    .filter(Boolean)
}

function buildApiError(err) {
  const detail = err?.response?.data?.detail

  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg).join(' ')
  }

  if (typeof detail === 'string') {
    return detail
  }

  return 'Failed to run SEO audit.'
}

function App() {
  const [website, setWebsite] = useState('')
  const [specificUrls, setSpecificUrls] = useState('')
  const [service, setService] = useState('')
  const [market, setMarket] = useState('')
  const [competitors, setCompetitors] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  async function runAudit() {
    const urls = parseLines(specificUrls)
    const competitorUrls = parseLines(competitors)

    if (!website.trim() && urls.length === 0) {
      setError('Provide either a website URL or at least one URL to audit.')
      return
    }

    if (competitorUrls.length < 3 || competitorUrls.length > 5) {
      setError('Provide between 3 and 5 competitor URLs.')
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await axios.post('http://127.0.0.1:8000/audit', {
        website: website.trim() || null,
        urls,
        service,
        market,
        competitors: competitorUrls,
      })

      setResult(response.data)
    } catch (err) {
      console.error(err)
      setError(buildApiError(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-[#f6f8fb] text-slate-900">
      <div className="mx-auto max-w-7xl px-6 py-12">
        <div className="mb-12">
          <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-slate-200 bg-white px-4 py-2 shadow-sm">
            <div className="h-2 w-2 rounded-full bg-emerald-500"></div>

            <span className="text-sm text-slate-600">
              AI-Powered SEO Intelligence
            </span>
          </div>

          <h1 className="mb-4 text-5xl font-bold tracking-tight">
            Agentic SEO Agent
          </h1>

          <p className="max-w-3xl text-xl leading-relaxed text-slate-500">
            Multi-step technical SEO auditing, content gap analysis, AI
            visibility review, and roadmap generation.
          </p>
        </div>

        <div className="mb-10 rounded-3xl border border-slate-200 bg-white p-8 shadow-sm">
          <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
            <InputField
              label="Website URL"
              value={website}
              onChange={setWebsite}
              placeholder="https://example.com"
              hint="Use this for homepage crawling."
            />

            <InputField
              label="Target Service"
              value={service}
              onChange={setService}
              placeholder="Dryer Vent Cleaning"
            />

            <InputField
              label="Target Market"
              value={market}
              onChange={setMarket}
              placeholder="Houston, TX"
            />

            <TextareaField
              label="Specific URLs to Audit"
              value={specificUrls}
              onChange={setSpecificUrls}
              placeholder={'https://example.com/services\nhttps://example.com/locations/houston'}
              hint="Optional. Add one URL per line."
            />

            <div className="md:col-span-2">
              <TextareaField
                label="Competitor URLs"
                value={competitors}
                onChange={setCompetitors}
                placeholder={'https://competitor1.com\nhttps://competitor2.com\nhttps://competitor3.com'}
                hint="Required. Add 3 to 5 competitors, one per line."
              />
            </div>
          </div>

          <button
            onClick={runAudit}
            disabled={loading}
            className="mt-8 rounded-2xl bg-slate-900 px-8 py-4 font-semibold text-white transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {loading ? 'Running AI SEO Agents...' : 'Run SEO Audit'}
          </button>

          {error && <div className="mt-4 text-red-500">{error}</div>}
        </div>

        {result && (
          <div className="space-y-10">
            <Card title="Audit Coverage">
              <div className="grid gap-4 md:grid-cols-2">
                <Metric label="Website" value={result.website || 'Provided URL set'} />
                <Metric
                  label="Audited URLs"
                  value={String(result.audit_urls?.length || 0)}
                />
                <Metric label="Service" value={result.service} />
                <Metric label="Market" value={result.market} />
              </div>

              <div className="mt-6 rounded-2xl border border-slate-200 bg-slate-50 p-5">
                <h3 className="mb-3 text-lg font-semibold">Audit URL List</h3>

                <ul className="space-y-2 text-sm text-slate-700">
                  {(result.audit_urls || []).map((url) => (
                    <li key={url} className="break-all">
                      {url}
                    </li>
                  ))}
                </ul>
              </div>
            </Card>

            <Card title="Technical SEO Audit">
              {result.technical_audit?.map((page) => (
                <div
                  key={page.url}
                  className="mb-6 rounded-2xl border border-slate-200 bg-slate-50 p-6"
                >
                  <div className="mb-5 flex flex-col gap-2 md:flex-row md:items-center md:justify-between">
                    <p className="break-all text-sm text-slate-500">{page.url}</p>

                    <div className="flex flex-wrap gap-3 text-sm text-slate-600">
                      <span>Status: {page.status_code ?? 'N/A'}</span>
                      <span>Speed Proxy: {page.response_time_ms ?? 'N/A'} ms</span>
                      <span>Internal Links: {page.internal_link_count ?? 0}</span>
                    </div>
                  </div>

                  {page.issues?.length === 0 ? (
                    <div className="font-medium text-emerald-600">
                      No major SEO issues detected.
                    </div>
                  ) : (
                    <div className="space-y-4">
                      {page.issues.map((issue, index) => (
                        <div
                          key={`${page.url}-${index}`}
                          className="rounded-xl border border-slate-200 bg-white p-5"
                        >
                          <div className="mb-2 flex items-center justify-between gap-4">
                            <h3 className="font-semibold">{issue.issue}</h3>

                            <span className="text-sm text-red-500">
                              {issue.severity}
                            </span>
                          </div>

                          <p className="mb-2 break-all text-xs uppercase tracking-wide text-slate-400">
                            {issue.url_affected}
                          </p>

                          <p className="text-sm text-slate-600">
                            {issue.recommended_fix}
                          </p>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </Card>

            <Card title="Content Gap Analysis">
              {Object.entries(CONTENT_GAP_LABELS).map(([key, label]) => (
                <GapSection
                  key={key}
                  title={label}
                  items={result.content_gaps?.[key] || []}
                />
              ))}
            </Card>

            <Card title="AI Search Visibility">
              {Object.entries(result.ai_visibility || {}).map(([key, section]) => (
                <div
                  key={key}
                  className="mb-6 rounded-2xl border border-slate-200 bg-slate-50 p-6"
                >
                  <h3 className="mb-2 text-2xl font-semibold capitalize">
                    {key.replaceAll('_', ' ')}
                  </h3>

                  <p className="mb-5 text-slate-500">Status: {section.status}</p>

                  <div className="mb-5">
                    <h4 className="mb-3 font-semibold">Weaknesses</h4>
                    <BulletList items={section.weaknesses} emptyText="No major weaknesses reported." />
                  </div>

                  <div>
                    <h4 className="mb-3 font-semibold">Recommended Improvements</h4>
                    <BulletList
                      items={section.recommended_improvements}
                      emptyText="No recommendations reported."
                    />
                  </div>
                </div>
              ))}
            </Card>

            <Card title="SEO Roadmap">
              {Object.entries(ROADMAP_LABELS).map(([key, label]) => (
                <RoadmapSection
                  key={key}
                  title={label}
                  items={result.roadmap?.[key] || []}
                />
              ))}
            </Card>

            <Card title="Validation and Errors">
              <div className="grid gap-4 md:grid-cols-2">
                <Metric
                  label="QA Status"
                  value={result.qa?.passed ? 'Passed' : 'Needs Review'}
                />
                <Metric
                  label="Tracked Errors"
                  value={String(result.errors?.length || 0)}
                />
              </div>

              <div className="mt-6">
                <h3 className="mb-3 text-lg font-semibold">Validated Sections</h3>

                <ul className="space-y-2 text-slate-700">
                  {Object.entries(result.qa?.validated_sections || {}).map(
                    ([key, value]) => (
                      <li key={key}>
                        {key}: {value ? 'Passed' : 'Failed'}
                      </li>
                    ),
                  )}
                </ul>
              </div>

              <div className="mt-6">
                <h3 className="mb-3 text-lg font-semibold">Warnings</h3>
                <BulletList
                  items={result.qa?.warnings || []}
                  emptyText="No warnings reported."
                />
              </div>

              <div className="mt-6">
                <h3 className="mb-3 text-lg font-semibold">Errors</h3>
                <BulletList
                  items={result.errors || []}
                  emptyText="No errors reported."
                />
              </div>
            </Card>
          </div>
        )}
      </div>
    </div>
  )
}

function Card({ title, children }) {
  return (
    <div className="rounded-3xl border border-slate-200 bg-white p-8 shadow-sm">
      <h2 className="mb-8 text-3xl font-bold">{title}</h2>
      {children}
    </div>
  )
}

function InputField({ label, value, onChange, placeholder, hint }) {
  return (
    <div>
      <label className="mb-2 block text-sm font-medium text-slate-600">
        {label}
      </label>

      <input
        type="text"
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder={placeholder}
        className="w-full rounded-2xl border border-slate-200 bg-slate-50 p-4 outline-none focus:ring-2 focus:ring-slate-300"
      />

      {hint && <p className="mt-2 text-xs text-slate-400">{hint}</p>}
    </div>
  )
}

function TextareaField({ label, value, onChange, placeholder, hint }) {
  return (
    <div>
      <label className="mb-2 block text-sm font-medium text-slate-600">
        {label}
      </label>

      <textarea
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder={placeholder}
        className="h-32 w-full rounded-2xl border border-slate-200 bg-slate-50 p-4 outline-none focus:ring-2 focus:ring-slate-300"
      />

      {hint && <p className="mt-2 text-xs text-slate-400">{hint}</p>}
    </div>
  )
}

function Metric({ label, value }) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-slate-50 p-5">
      <p className="text-sm uppercase tracking-wide text-slate-400">{label}</p>
      <p className="mt-2 text-lg font-semibold text-slate-900">{value}</p>
    </div>
  )
}

function GapSection({ title, items }) {
  return (
    <div className="mb-10">
      <h3 className="mb-5 text-2xl font-semibold">{title}</h3>

      {items.length === 0 ? (
        <p className="text-slate-500">No gaps reported in this category.</p>
      ) : (
        <div className="space-y-4">
          {items.map((item, index) => (
            <div
              key={`${title}-${index}`}
              className="rounded-2xl border border-slate-200 bg-slate-50 p-6"
            >
              <div className="mb-2 flex items-center justify-between gap-4">
                <h4 className="font-semibold">{item.gap}</h4>

                <span className="text-sm text-red-500">
                  {item.priority_level}
                </span>
              </div>

              <p className="mb-3 text-sm text-slate-600">{item.why_it_matters}</p>
              <p className="text-sm font-medium text-slate-800">
                Recommended asset: {item.recommended_asset}
              </p>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

function RoadmapSection({ title, items }) {
  return (
    <div className="mb-10">
      <h3 className="mb-5 text-2xl font-semibold">{title}</h3>

      {items.length === 0 ? (
        <p className="text-slate-500">No actions reported in this category.</p>
      ) : (
        <div className="space-y-4">
          {items.map((item, index) => (
            <div
              key={`${title}-${index}`}
              className="rounded-2xl border border-slate-200 bg-slate-50 p-6"
            >
              <div className="mb-2 flex items-center justify-between gap-4">
                <h4 className="font-semibold">{item.action}</h4>

                <span className="text-sm text-red-500">{item.priority}</span>
              </div>

              <p className="text-sm text-slate-600">{item.why_it_matters}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

function BulletList({ items, emptyText }) {
  if (!items || items.length === 0) {
    return <p className="text-slate-500">{emptyText}</p>
  }

  return (
    <ul className="list-disc space-y-2 pl-5 text-slate-700">
      {items.map((item, index) => (
        <li key={index}>{item}</li>
      ))}
    </ul>
  )
}

export default App
