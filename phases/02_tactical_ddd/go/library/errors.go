// ドメインエラー (sentinel)。
// Python の class 階層と違い、Go では errors.New で値として定義する。
// errors.Is で比較できるようにラップして使う。

package library

import "errors"

var (
	ErrCannotBorrow      = errors.New("cannot borrow")
	ErrBookNotAvailable  = errors.New("book not available")
	ErrCannotReturn      = errors.New("cannot return")
)
