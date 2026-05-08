package memory

import "time"

// SystemClock は本番用。実時刻を返す。
type SystemClock struct{}

func NewSystemClock() *SystemClock { return &SystemClock{} }

func (SystemClock) Today() time.Time {
	now := time.Now()
	return time.Date(now.Year(), now.Month(), now.Day(), 0, 0, 0, 0, time.UTC)
}

// FixedClock はテスト用。指定した日付を常に返す。
type FixedClock struct {
	today time.Time
}

func NewFixedClock(t time.Time) *FixedClock { return &FixedClock{today: t} }

func (c *FixedClock) Today() time.Time { return c.today }

func (c *FixedClock) Advance(days int) {
	c.today = c.today.AddDate(0, 0, days)
}
