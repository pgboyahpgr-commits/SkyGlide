package main

import "errors"

// Only return curated status messages across the WebView boundary.
type accountNotice string

func (n accountNotice) Error() string { return string(n) }

func httpNotice(status int) accountNotice {
	switch status {
	case 400:
		return "Request rejected. Reconnect for a fresh sign-in or choose another model."
	case 401:
		return "Session expired. Reconnect your account."
	case 403:
		return "Your account, workspace or region does not allow this request. Local mode is available."
	case 429:
		return "Usage limit reached. Try again later or use local mode."
	}
	if status >= 500 {
		return "The service is unavailable. Try again later."
	}
	return "Connection failed. Check your network."
}
func failureNotice(reason any) string {
	var message accountNotice
	if err, ok := reason.(error); ok && errors.As(err, &message) {
		return message.Error()
	}
	return "Couldn’t verify the session. Check your clock, connection and selected account."
}
