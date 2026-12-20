//go:build !windows

package main

// Allow pure protocol tests on Linux. Credentials require DPAPI.
func protect([]byte, bool) []byte { panic(invalid) }
func openBrowser(string)          { panic(invalid) }
