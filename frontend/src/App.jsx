import { useCallback, useEffect, useState } from 'react'
import './App.css'

const currentYear = new Date().getFullYear()
const todayLabel = new Intl.DateTimeFormat(undefined, { weekday: 'short', month: 'short', day: 'numeric' }).format(new Date())

async function api(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...options.headers },
  })
  const data = response.status === 204 ? null : await response.json().catch(() => null)
  if (!response.ok) {
    const detail = data?.detail
    const message = Array.isArray(detail)
      ? detail.map((item) => item.msg).join('; ')
      : detail || `Request failed (${response.status})`
    throw new Error(message)
  }
  return data
}

function initials(name = '') {
  return name.trim().split(/\s+/).slice(0, 2).map((part) => part[0] || '').join('').toUpperCase()
}

function EmployeeName({ employee }) {
  if (!employee) return <span className="muted">Unknown employee</span>
  return (
    <span className="employee">
      <span className="avatar">{initials(employee.name)}</span>
      <span><strong>{employee.name}</strong><small>{employee.email}</small></span>
    </span>
  )
}

function Modal({ title, eyebrow, onClose, children }) {
  return (
    <div className="modal-backdrop" onMouseDown={(event) => {
      if (event.target === event.currentTarget) onClose()
    }}>
      <section className="modal" role="dialog" aria-modal="true" aria-labelledby="modal-title">
        <header className="modal-heading">
          <div><p className="eyebrow">{eyebrow}</p><h2 id="modal-title">{title}</h2></div>
          <button className="icon-button" type="button" onClick={onClose} aria-label="Close dialog">×</button>
        </header>
        {children}
      </section>
    </div>
  )
}

function App() {
  const [employees, setEmployees] = useState([])
  const [types, setTypes] = useState([])
  const [balances, setBalances] = useState([])
  const [requests, setRequests] = useState([])
  const [filter, setFilter] = useState('all')
  const [modal, setModal] = useState('')
  const [notice, setNotice] = useState(null)
  const [busy, setBusy] = useState(false)
  const [loading, setLoading] = useState(true)

  const refresh = useCallback(async () => {
    try {
      const [employeeRows, typeRows, balanceRows, requestRows] = await Promise.all([
        api('/employees'),
        api('/leave-types'),
        api('/leave-balances'),
        api('/leave-requests'),
      ])
      setEmployees(employeeRows)
      setTypes(typeRows)
      setBalances(balanceRows)
      setRequests(requestRows)
      setNotice(null)
    } catch (error) {
      setNotice({ message: `Could not load workspace data: ${error.message}`, error: true })
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    const timer = window.setTimeout(refresh, 0)
    return () => window.clearTimeout(timer)
  }, [refresh])

  function announce(message, error = false) {
    setNotice({ message, error })
    window.setTimeout(() => setNotice(null), 5000)
  }

  async function submit(event, path, transform, successMessage, closeModal = false) {
    event.preventDefault()
    const form = event.currentTarget
    const values = Object.fromEntries(new FormData(form).entries())
    setBusy(true)
    try {
      await api(path, { method: 'POST', body: JSON.stringify(transform(values)) })
      form.reset()
      if (closeModal) setModal('')
      announce(successMessage)
      await refresh()
    } catch (error) {
      announce(error.message, true)
    } finally {
      setBusy(false)
    }
  }

  async function updateStatus(requestId, status) {
    setBusy(true)
    try {
      await api(`/leave-requests/${requestId}/status`, {
        method: 'PATCH',
        body: JSON.stringify({ status }),
      })
      announce(`Request ${status}.`)
      await refresh()
    } catch (error) {
      announce(error.message, true)
    } finally {
      setBusy(false)
    }
  }

  const employeeMap = new Map(employees.map((employee) => [employee.id, employee]))
  const typeMap = new Map(types.map((type) => [type.id, type]))
  const filteredRequests = requests.filter((request) => filter === 'all' || request.status === filter)

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="/"><span className="brand-mark">L</span><span>leaveboard<small>PEOPLE OPERATIONS</small></span></a>
        <p className="side-label">WORKSPACE</p>
        <a className="side-link active" href="#overview"><span>◫</span> Overview</a>
        <a className="side-link" href="#requests"><span>▤</span> Leave requests</a>
        <a className="side-link" href="#people"><span>♙</span> People &amp; balances</a>
        <div className="sidebar-bottom"><span className="online-dot" /><span>API connected<small>Leave management</small></span></div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumb">Workspace <span>/</span> Leave management</div>
          <div className="topbar-right">
            <span className="today">{todayLabel}</span>
            <button className="button button-primary" onClick={() => setModal('request')} disabled={!employees.length || !types.length}>＋ New request</button>
          </div>
        </header>

        <section className="page-heading" id="overview">
          <div><p className="eyebrow">PEOPLE OPERATIONS</p><h1>Leave overview</h1><p className="subheading">A clear view of your team's time away.</p></div>
          <button className="button button-quiet" onClick={refresh} disabled={loading}>↻ <span>Refresh</span></button>
        </section>

        {notice && <div className={`notice${notice.error ? ' error' : ''}`} role="status">{notice.message}</div>}

        <section className="stats-grid" aria-label="Leave summary">
          <article className="stat-card"><span className="stat-icon icon-blue">♙</span><span className="stat-label">Team members</span><strong>{employees.length}</strong><small>Registered employees</small></article>
          <article className="stat-card"><span className="stat-icon icon-amber">◷</span><span className="stat-label">Awaiting review</span><strong>{requests.filter((item) => item.status === 'pending').length}</strong><small>Requests to review</small></article>
          <article className="stat-card"><span className="stat-icon icon-green">✓</span><span className="stat-label">Approved</span><strong>{requests.filter((item) => item.status === 'approved').length}</strong><small>Approved requests</small></article>
          <article className="stat-card"><span className="stat-icon icon-purple">▧</span><span className="stat-label">Leave categories</span><strong>{types.length}</strong><small>Available leave types</small></article>
        </section>

        <section className="content-grid">
          <article className="panel" id="requests">
            <div className="panel-heading">
              <div><p className="eyebrow">INBOX</p><h2>Leave requests</h2></div>
              <select className="filter-select" aria-label="Filter requests" value={filter} onChange={(event) => setFilter(event.target.value)}>
                <option value="all">All requests</option><option value="pending">Pending</option><option value="approved">Approved</option><option value="rejected">Rejected</option>
              </select>
            </div>
            <div className="table-wrap">
              <table>
                <thead><tr><th>EMPLOYEE</th><th>LEAVE TYPE</th><th>DATES</th><th>DAYS</th><th>STATUS</th><th /></tr></thead>
                <tbody>
                  {loading && <tr><td className="empty-state" colSpan="6">Loading requests…</td></tr>}
                  {!loading && filteredRequests.length === 0 && <tr><td className="empty-state" colSpan="6">{requests.length ? 'No requests match this filter.' : 'No leave requests yet. Submit one to see it here.'}</td></tr>}
                  {filteredRequests.map((request) => (
                    <tr key={request.id}>
                      <td><EmployeeName employee={employeeMap.get(request.employee_id)} /></td>
                      <td>{typeMap.get(request.leave_type_id)?.name || 'Unknown type'}</td>
                      <td>{request.start_date} – {request.end_date}</td>
                      <td>{request.days}</td>
                      <td><span className={`status status-${request.status}`}>{request.status}</span></td>
                      <td>{request.status === 'pending' && <div className="row-actions">
                        <button className="mini-button" disabled={busy} onClick={() => updateStatus(request.id, 'approved')}>Approve</button>
                        <button className="mini-button" disabled={busy} onClick={() => updateStatus(request.id, 'rejected')}>Reject</button>
                      </div>}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </article>

          <aside className="panel setup-panel">
            <div className="panel-heading"><div><p className="eyebrow">GET STARTED</p><h2>Workspace setup</h2></div></div>
            <p className="panel-description">Add the basics before submitting a leave request.</p>
            <form className="compact-form" onSubmit={(event) => submit(event, '/employees', (values) => values, 'Team member added.')}>
              <h3>Add a team member</h3>
              <label>Name<input name="name" required maxLength="100" placeholder="e.g. Maya Chen" /></label>
              <label>Email<input name="email" type="email" required maxLength="255" placeholder="maya@company.com" /></label>
              <label>Department<input name="department" required maxLength="100" placeholder="e.g. Design" /></label>
              <button className="button button-secondary" disabled={busy} type="submit">Add employee</button>
            </form>
            <form className="compact-form" onSubmit={(event) => submit(event, '/leave-types', (values) => ({ ...values, annual_allowance: Number(values.annual_allowance) }), 'Leave category created.')}>
              <h3>Create leave category</h3>
              <label>Category name<input name="name" required maxLength="100" placeholder="e.g. Annual leave" /></label>
              <label>Annual allowance <span className="input-suffix"><input name="annual_allowance" type="number" min="0.5" step="0.5" required placeholder="20" /><span>days</span></span></label>
              <button className="button button-secondary" disabled={busy} type="submit">Add leave category</button>
            </form>
          </aside>
        </section>

        <section className="panel balances-panel" id="people">
          <div className="panel-heading">
            <div><p className="eyebrow">TEAM</p><h2>Leave balances</h2></div>
            <button className="button button-quiet" onClick={() => setModal('balance')} disabled={!employees.length || !types.length}>＋ Assign balance</button>
          </div>
          <div className="table-wrap">
            <table>
              <thead><tr><th>EMPLOYEE</th><th>LEAVE TYPE</th><th>YEAR</th><th>ALLOCATED</th><th>USED</th><th>AVAILABLE</th></tr></thead>
              <tbody>
                {balances.length === 0 && <tr><td className="empty-state" colSpan="6">No balances assigned yet. Use “Assign balance” to get started.</td></tr>}
                {balances.map((balance) => (
                  <tr key={balance.id}>
                    <td><EmployeeName employee={employeeMap.get(balance.employee_id)} /></td>
                    <td>{typeMap.get(balance.leave_type_id)?.name || 'Unknown type'}</td>
                    <td>{balance.year}</td><td>{balance.allocated} days</td><td>{balance.used} days</td><td><strong>{balance.remaining ?? balance.allocated - balance.used} days</strong></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
        <footer>Leaveboard <span>·</span> Simple, thoughtful time-off management</footer>
      </main>

      {modal === 'request' && <Modal title="New leave request" eyebrow="TIME OFF" onClose={() => setModal('')}>
        <form onSubmit={(event) => submit(event, '/leave-requests', (values) => ({
          ...values,
          employee_id: Number(values.employee_id),
          leave_type_id: Number(values.leave_type_id),
          reason: values.reason || null,
        }), 'Leave request submitted.', true)}>
          <label>Team member<select name="employee_id" required>{employees.map((employee) => <option key={employee.id} value={employee.id}>{employee.name} · {employee.department}</option>)}</select></label>
          <label>Leave category<select name="leave_type_id" required>{types.map((type) => <option key={type.id} value={type.id}>{type.name}</option>)}</select></label>
          <div className="form-row">
            <label>Start date<input name="start_date" type="date" required /></label>
            <label>End date<input name="end_date" type="date" required /></label>
          </div>
          <label>Reason <span className="optional">(optional)</span><textarea name="reason" maxLength="500" rows="3" placeholder="Add a note for the reviewer" /></label>
          <div className="dialog-actions"><button className="button button-quiet" type="button" onClick={() => setModal('')}>Cancel</button><button className="button button-primary" disabled={busy} type="submit">Submit request</button></div>
        </form>
      </Modal>}

      {modal === 'balance' && <Modal title="Assign leave balance" eyebrow="TEAM SETUP" onClose={() => setModal('')}>
        <form onSubmit={(event) => submit(event, '/leave-balances', (values) => ({
          ...values,
          employee_id: Number(values.employee_id),
          leave_type_id: Number(values.leave_type_id),
          year: Number(values.year),
          allocated: Number(values.allocated),
        }), 'Leave balance assigned.', true)}>
          <label>Team member<select name="employee_id" required>{employees.map((employee) => <option key={employee.id} value={employee.id}>{employee.name} · {employee.department}</option>)}</select></label>
          <label>Leave category<select name="leave_type_id" required>{types.map((type) => <option key={type.id} value={type.id}>{type.name}</option>)}</select></label>
          <div className="form-row">
            <label>Year<input name="year" type="number" min="2000" max="2100" defaultValue={currentYear} required /></label>
            <label>Allocated days<input name="allocated" type="number" min="0" step="0.5" required /></label>
          </div>
          <div className="dialog-actions"><button className="button button-quiet" type="button" onClick={() => setModal('')}>Cancel</button><button className="button button-primary" disabled={busy} type="submit">Assign balance</button></div>
        </form>
      </Modal>}
    </div>
  )
}

export default App
