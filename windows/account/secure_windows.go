package main

import (
	"runtime"
	"syscall"
	"unsafe"
)

type blob struct {
	Size uint32
	Data *byte
}

func protect(data []byte, encrypt bool) []byte {
	need(len(data) > 0)
	in := blob{uint32(len(data)), &data[0]}
	var out blob
	op := "CryptProtectData"
	if !encrypt {
		op = "CryptUnprotectData"
	}
	ok, _, _ := syscall.NewLazyDLL("crypt32.dll").NewProc(op).Call(uintptr(unsafe.Pointer(&in)), 0, 0, 0, 0, 1, uintptr(unsafe.Pointer(&out)))
	runtime.KeepAlive(data)
	need(ok != 0)
	defer syscall.LocalFree(syscall.Handle(unsafe.Pointer(out.Data)))
	return append([]byte(nil), unsafe.Slice(out.Data, out.Size)...)
}
func openBrowser(url string) {
	ptr, err := syscall.UTF16PtrFromString(url)
	must(err)
	code, _, _ := syscall.NewLazyDLL("shell32.dll").NewProc("ShellExecuteW").Call(0, 0, uintptr(unsafe.Pointer(ptr)), 0, 0, 1)
	runtime.KeepAlive(ptr)
	need(code > 32)
}
