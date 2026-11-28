import { Component, type ErrorInfo, type ReactNode } from 'react';

/** Catches render errors so a client bug shows a recovery message instead of a blank page. */
export class ErrorBoundary extends Component<{ children: ReactNode; onReset?: () => void; label?: string }, { error: Error | null }> {
  state: { error: Error | null } = { error: null };
  static getDerivedStateFromError(error: Error) { return { error }; }
  componentDidCatch(error: Error, info: ErrorInfo) { console.error('client render failed', error, info.componentStack); }
  render() {
    if (!this.state.error) return this.props.children;
    return (
      <section className="card waiting" role="alert">
        <h2>Something went wrong</h2>
        <p>The {this.props.label ?? 'page'} hit an unexpected error: <code>{this.state.error.message}</code></p>
        <p className="muted">Your seat is safe on the server. Reload to reconnect; in a lost tab, use your reclaim code.</p>
        <div className="row">
          <button className="primary" onClick={() => location.reload()}>Reload</button>
          {this.props.onReset && <button onClick={() => { this.setState({ error: null }); this.props.onReset!(); }}>Back to lobby</button>}
        </div>
      </section>
    );
  }
}
