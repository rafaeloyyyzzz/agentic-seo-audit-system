import { useState } from 'react'
import axios from 'axios'

function App() {

  const [website, setWebsite] = useState('')
  const [service, setService] = useState('')
  const [market, setMarket] = useState('')
  const [competitors, setCompetitors] = useState('')

  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  async function runAudit() {

    setLoading(true)
    setError('')
    setResult(null)

    try {

      const response = await axios.post(
        'http://127.0.0.1:8000/audit',
        {
          website,
          service,
          market,
          competitors: competitors
            .split('\n')
            .map(c => c.trim())
            .filter(c => c !== '')
        }
      )

      setResult(response.data)

    } catch (err) {

      console.error(err)
      setError('Failed to run SEO audit.')

    }

    setLoading(false)
  }

  return (

    <div className="min-h-screen bg-[#f6f8fb] text-slate-900">

      <div className="max-w-7xl mx-auto px-6 py-12">

        {/* HEADER */}

        <div className="mb-12">

          <div className="inline-flex items-center gap-2 bg-white border border-slate-200 rounded-full px-4 py-2 mb-6 shadow-sm">

            <div className="w-2 h-2 rounded-full bg-emerald-500"></div>

            <span className="text-sm text-slate-600">
              AI-Powered SEO Intelligence
            </span>

          </div>

          <h1 className="text-5xl font-bold tracking-tight mb-4">

            Agentic SEO Audit System

          </h1>

          <p className="text-slate-500 text-xl max-w-3xl leading-relaxed">

            Technical SEO auditing, content gap detection,
            AI search visibility analysis, and automated SEO roadmaps.

          </p>

        </div>

        {/* INPUT CARD */}

        <div className="bg-white border border-slate-200 rounded-3xl p-8 shadow-sm mb-10">

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">

            <InputField
              label="Website URL"
              value={website}
              onChange={setWebsite}
              placeholder="https://example.com"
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

            <div>

              <label className="block mb-2 text-sm font-medium text-slate-600">
                Competitor URLs
              </label>

              <textarea
                value={competitors}
                onChange={(e) => setCompetitors(e.target.value)}
                placeholder={`https://competitor1.com\nhttps://competitor2.com`}
                className="w-full bg-slate-50 border border-slate-200 rounded-2xl p-4 h-32 outline-none focus:ring-2 focus:ring-slate-300"
              />

            </div>

          </div>

          <button
            onClick={runAudit}
            disabled={loading}
            className="mt-8 bg-slate-900 text-white px-8 py-4 rounded-2xl font-semibold hover:opacity-90 transition"
          >

            {loading
              ? 'Running AI SEO Agents...'
              : 'Run SEO Audit'}

          </button>

          {error && (

            <div className="mt-4 text-red-500">
              {error}
            </div>

          )}

        </div>

        {/* RESULTS */}

        {result && (

          <div className="space-y-10">

            {/* TECHNICAL SEO */}

            <Card title="Technical SEO Audit">

              {result.technical_audit?.map((page, index) => (

                <div
                  key={index}
                  className="bg-slate-50 border border-slate-200 rounded-2xl p-6 mb-6"
                >

                  <p className="text-sm text-slate-500 mb-5 break-all">
                    {page.url}
                  </p>

                  {page.issues?.length === 0 ? (

                    <div className="text-emerald-600 font-medium">
                      No major SEO issues detected.
                    </div>

                  ) : (

                    <div className="space-y-4">

                      {page.issues.map((issue, i) => (

                        <div
                          key={i}
                          className="bg-white border border-slate-200 rounded-xl p-5"
                        >

                          <div className="flex justify-between items-center mb-2">

                            <h3 className="font-semibold">
                              {issue.issue}
                            </h3>

                            <span className="text-sm text-red-500">
                              {issue.severity}
                            </span>

                          </div>

                          <p className="text-slate-600 text-sm">
                            {issue.recommended_fix}
                          </p>

                        </div>

                      ))}

                    </div>

                  )}

                </div>

              ))}

            </Card>

            {/* CONTENT GAPS */}

            <Card title="Content Gap Analysis">

              <Section
                title="Missing Services"
                items={result.content_gaps?.missing_services}
              />

              <Section
                title="Missing Location Pages"
                items={result.content_gaps?.missing_location_pages}
              />

              <Section
                title="Missing FAQs"
                items={result.content_gaps?.missing_faqs}
              />

              <Section
                title="Missing Blog Topics"
                items={result.content_gaps?.missing_blog_topics}
              />

            </Card>

            {/* AI VISIBILITY */}

            <Card title="AI Search Visibility">

              {Object.entries(
                result.ai_visibility?.ai_search_visibility_weaknesses || {}
              ).map(([key, section], index) => (

                <div
                  key={index}
                  className="bg-slate-50 border border-slate-200 rounded-2xl p-6 mb-6"
                >

                  <h3 className="text-2xl font-semibold mb-2 capitalize">

                    {key.replaceAll('_', ' ')}

                  </h3>

                  <p className="text-slate-500 mb-5">

                    Status: {section.status}

                  </p>

                  <div className="mb-5">

                    <h4 className="font-semibold mb-3">
                      Observations
                    </h4>

                    <ul className="space-y-2 list-disc pl-5 text-slate-700">

                      {section.observations?.map((obs, i) => (
                        <li key={i}>{obs}</li>
                      ))}

                    </ul>

                  </div>

                  <div>

                    <h4 className="font-semibold mb-3">
                      Recommendations
                    </h4>

                    <ul className="space-y-2 list-disc pl-5 text-slate-700">

                      {section.recommendations?.map((rec, i) => (
                        <li key={i}>{rec}</li>
                      ))}

                    </ul>

                  </div>

                </div>

              ))}

            </Card>

            {/* ROADMAP */}

            <Card title="SEO Roadmap">

              <pre className="bg-slate-50 border border-slate-200 rounded-2xl p-6 overflow-auto text-sm text-slate-700">
                {JSON.stringify(result.roadmap, null, 2)}
              </pre>

            </Card>

          </div>

        )}

      </div>

    </div>

  )
}

function Card({ title, children }) {

  return (

    <div className="bg-white border border-slate-200 rounded-3xl p-8 shadow-sm">

      <h2 className="text-3xl font-bold mb-8">
        {title}
      </h2>

      {children}

    </div>

  )
}

function InputField({
  label,
  value,
  onChange,
  placeholder
}) {

  return (

    <div>

      <label className="block mb-2 text-sm font-medium text-slate-600">
        {label}
      </label>

      <input
        type="text"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        className="w-full bg-slate-50 border border-slate-200 rounded-2xl p-4 outline-none focus:ring-2 focus:ring-slate-300"
      />

    </div>

  )
}

function Section({ title, items }) {

  if (!items || items.length === 0) return null

  return (

    <div className="mb-10">

      <h3 className="text-2xl font-semibold mb-5">
        {title}
      </h3>

      <ul className="space-y-3 list-disc pl-5 text-slate-700">

        {items.map((item, index) => (
          <li key={index}>{item}</li>
        ))}

      </ul>

    </div>

  )
}

export default App