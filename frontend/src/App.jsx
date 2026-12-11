import { useState } from 'react'
import {
  FileText,
  Upload,
  ShieldCheck,
  AlertTriangle,
  CheckCircle2,
  RefreshCw,
  FileSearch,
  Clock3,
} from 'lucide-react'
import './App.css'

const API_URL = 'http://127.0.0.1:8000'

function App() {
  const [file, setFile] = useState(null)
  const [invoiceData, setInvoiceData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [dragging, setDragging] = useState(false)

  const handleFileChange = (selectedFile) => {
    if (!selectedFile) return

    const allowedTypes = [
      'application/pdf',
      'image/jpeg',
      'image/png',
    ]

    if (!allowedTypes.includes(selectedFile.type)) {
      setError('Please select a PDF, JPG or PNG file.')
      return
    }

    if (selectedFile.size > 10 * 1024 * 1024) {
      setError('File size must be less than 10 MB.')
      return
    }

    setFile(selectedFile)
    setInvoiceData(null)
    setError('')
  }

  const uploadInvoice = async () => {
    if (!file) {
      setError('Please select an invoice first.')
      return
    }

    setLoading(true)
    setError('')
    setInvoiceData(null)

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await fetch(`${API_URL}/invoices`, {
        method: 'POST',
        body: formData,
      })

      const result = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof result.detail === 'string'
            ? result.detail
            : 'Unable to process this invoice.'
        )
      }

      setInvoiceData(result)
    } catch (err) {
      setError(
        err.message || 'Could not connect to the invoice server.'
      )
    } finally {
      setLoading(false)
    }
  }

  const resetPage = () => {
    setFile(null)
    setInvoiceData(null)
    setError('')
  }

  const validation = invoiceData?.validation
  const invoice = invoiceData?.invoice

  return (
    <main className="app-shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-icon">
            <FileText size={21} />
          </div>
          <div>
            <h1>Invoice Desk</h1>
            <p>Accounts payable workspace</p>
          </div>
        </div>

        <div className="topbar-right">
          <span className="system-status">
            <span className="status-dot"></span>
            Review system
          </span>
        </div>
      </header>

      <section className="page-heading">
        <div>
          <p className="eyebrow">INVOICE MANAGEMENT</p>
          <h2>Invoice verification</h2>
          <p className="page-description">
            Extract invoice details, check for issues and review
            before processing payment.
          </p>
        </div>
        <div className="security-note">
          <ShieldCheck size={18} />
          <span>Human approval required</span>
        </div>
      </section>

      <section className="workspace">
        <div className="main-column">
          <div className="panel upload-panel">
            <div className="panel-heading">
              <div>
                <h3>Upload an invoice</h3>
                <p>Choose a document to begin verification.</p>
              </div>
              <span className="step-label">STEP 01</span>
            </div>

            <label
              className={`drop-zone ${dragging ? 'dragging' : ''}`}
              onDragOver={(event) => {
                event.preventDefault()
                setDragging(true)
              }}
              onDragLeave={() => setDragging(false)}
              onDrop={(event) => {
                event.preventDefault()
                setDragging(false)
                handleFileChange(event.dataTransfer.files[0])
              }}
            >
              <input
                type="file"
                accept=".pdf,.jpg,.jpeg,.png"
                onChange={(event) =>
                  handleFileChange(event.target.files[0])
                }
              />

              <div className="upload-icon">
                <Upload size={23} />
              </div>

              <strong>
                {file ? file.name : 'Drop your invoice here'}
              </strong>

              <span>
                {file
                  ? 'File selected and ready to process'
                  : 'or click to browse your files'}
              </span>

              <small>PDF, JPG or PNG · Maximum file size 10 MB</small>
            </label>

            {file && (
              <div className="selected-file">
                <div className="file-info">
                  <FileText size={19} />
                  <div>
                    <strong>{file.name}</strong>
                    <span>
                      {(file.size / 1024 / 1024).toFixed(2)} MB
                    </span>
                  </div>
                </div>
                <button
                  className="text-button"
                  onClick={resetPage}
                  type="button"
                >
                  Remove
                </button>
              </div>
            )}

            {error && (
              <div className="error-message">
                <AlertTriangle size={17} />
                {error}
              </div>
            )}

            <button
              className="primary-button"
              onClick={uploadInvoice}
              disabled={!file || loading}
              type="button"
            >
              {loading ? (
                <>
                  <RefreshCw size={17} className="spin" />
                  Processing invoice...
                </>
              ) : (
                <>
                  <FileSearch size={17} />
                  Extract and verify
                </>
              )}
            </button>
          </div>

          {invoiceData && (
            <div className="panel result-panel">
              <div className="panel-heading">
                <div>
                  <h3>Extracted invoice details</h3>
                  <p>
                    Invoice #{invoiceData.invoice_id} ·{' '}
                    {invoiceData.filename}
                  </p>
                </div>
                <span className="step-label">STEP 02</span>
              </div>

              <div
                className={`review-banner ${
                  validation.review_required ? 'needs-review' : 'checks-passed'
                }`}
              >
                {validation.review_required ? (
                  <AlertTriangle size={21} />
                ) : (
                  <CheckCircle2 size={21} />
                )}
                <div>
                  <strong>{validation.status}</strong>
                  <p>
                    {validation.review_required
                      ? 'Please check the issues listed below.'
                      : 'Automated checks found no issues. Clerk review is still required.'}
                  </p>
                </div>
              </div>

              <div className="details-grid">
                <Detail label="Vendor" value={invoice.vendor} />
                <Detail label="Invoice number" value={invoice.invoice_number} />
                <Detail label="Invoice date" value={invoice.invoice_date} />
                <Detail label="Due date" value={invoice.due_date} />
              </div>

              <div className="amount-section">
                <h4>Invoice amounts</h4>
                <div className="amount-row">
                  <span>Subtotal</span>
                  <strong>{formatAmount(invoice.subtotal)}</strong>
                </div>
                <div className="amount-row">
                  <span>Tax</span>
                  <strong>{formatAmount(invoice.tax)}</strong>
                </div>
                <div className="amount-row total-row">
                  <span>Total amount</span>
                  <strong>{formatAmount(invoice.total)}</strong>
                </div>
              </div>

              <div className="line-items-section">
                <h4>Line items</h4>

                {invoice.line_items?.length ? (
                  <div className="table-wrap">
                    <table>
                      <thead>
                        <tr>
                          <th>Description</th>
                          <th>Qty</th>
                          <th>Rate</th>
                          <th>Amount</th>
                        </tr>
                      </thead>
                      <tbody>
                        {invoice.line_items.map((item, index) => (
                          <tr key={index}>
                            <td>{item.description}</td>
                            <td>{item.quantity}</td>
                            <td>{formatAmount(item.rate)}</td>
                            <td>{formatAmount(item.amount)}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <p className="muted-text">
                    No line items could be extracted. Please check the original document.
                  </p>
                )}
              </div>

              {validation.issues.length > 0 && (
                <div className="issues-section">
                  <h4>
                    <AlertTriangle size={17} />
                    Items requiring attention
                  </h4>
                  {validation.issues.map((issue, index) => (
                    <p className="issue-item" key={index}>
                      {issue}
                    </p>
                  ))}
                </div>
              )}

              <div className="decision-note">
                <ShieldCheck size={19} />
                <div>
                  <strong>Payment has not been approved</strong>
                  <p>
                    This tool provides extraction and verification
                    assistance only. A clerk must review the original
                    invoice and make the final decision.
                  </p>
                </div>
              </div>

              <button
                className="secondary-button"
                onClick={resetPage}
                type="button"
              >
                <RefreshCw size={16} />
                Review another invoice
              </button>
            </div>
          )}
        </div>

        <aside className="side-column">
          <div className="panel guidance-panel">
            <div className="side-heading">
              <ShieldCheck size={19} />
              <h3>Review guidelines</h3>
            </div>

            <div className="guideline">
              <span className="guideline-number">01</span>
              <div>
                <strong>Check supplier details</strong>
                <p>Confirm the vendor and invoice number against the original document.</p>
              </div>
            </div>

            <div className="guideline">
              <span className="guideline-number">02</span>
              <div>
                <strong>Check the amounts</strong>
                <p>Compare subtotal, tax, total and line items.</p>
              </div>
            </div>

            <div className="guideline">
              <span className="guideline-number">03</span>
              <div>
                <strong>Look for duplicates</strong>
                <p>Check whether the same supplier invoice has already been recorded.</p>
              </div>
            </div>
          </div>

          <div className="panel safety-panel">
            <div className="safety-icon">
              <Clock3 size={20} />
            </div>
            <h3>Human review comes first</h3>
            <p>
              Extracted information can be incomplete or incorrect.
              Always compare it with the source invoice before
              taking action.
            </p>
          </div>

          <div className="side-footer">
            <span className="status-dot"></span>
            Connected to local invoice service
          </div>
        </aside>
      </section>

      <footer className="page-footer">
        <span>Invoice Desk</span>
        <span>Invoice verification · Local development version</span>
      </footer>
    </main>
  )
}

function Detail({ label, value }) {
  return (
    <div className="detail-card">
      <span>{label}</span>
      <strong>{value || 'Not identified'}</strong>
    </div>
  )
}

function formatAmount(value) {
  if (value === null || value === undefined) return 'Not identified'

  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
  }).format(value)
}

export default App
