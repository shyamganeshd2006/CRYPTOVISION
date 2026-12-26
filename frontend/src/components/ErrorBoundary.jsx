import { Component } from 'react'

export default class ErrorBoundary extends Component {
  state = { failed: false }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  render() {
    if (!this.state.failed) return this.props.children
    return (
      <div className="rounded-xl border border-red-900 p-5 text-red-300">
        Something went wrong on this page. Please reload.
      </div>
    )
  }
}