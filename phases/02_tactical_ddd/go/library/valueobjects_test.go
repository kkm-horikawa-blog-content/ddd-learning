package library

import (
	"testing"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

func TestMemberID(t *testing.T) {
	t.Run("valid", func(t *testing.T) {
		id, err := NewMemberID("m-12345678")
		require.NoError(t, err)
		assert.Equal(t, "m-12345678", id.String())
	})

	t.Run("empty rejected", func(t *testing.T) {
		_, err := NewMemberID("")
		assert.Error(t, err)
	})

	t.Run("prefix required", func(t *testing.T) {
		_, err := NewMemberID("12345678")
		assert.Error(t, err)
	})

	t.Run("equality by value", func(t *testing.T) {
		a, _ := NewMemberID("m-001")
		b, _ := NewMemberID("m-001")
		assert.Equal(t, a, b)
	})

	t.Run("zero detected", func(t *testing.T) {
		var zero MemberID
		assert.True(t, zero.IsZero())
	})

	t.Run("generate is unique", func(t *testing.T) {
		a := GenerateMemberID()
		b := GenerateMemberID()
		assert.NotEqual(t, a, b)
	})
}

func TestBookID(t *testing.T) {
	t.Run("valid", func(t *testing.T) {
		id, err := NewBookID("b-abc")
		require.NoError(t, err)
		assert.Equal(t, "b-abc", id.String())
	})

	t.Run("prefix required", func(t *testing.T) {
		_, err := NewBookID("abc")
		assert.Error(t, err)
	})
}

func TestMoney(t *testing.T) {
	t.Run("zero", func(t *testing.T) {
		assert.Equal(t, 0, ZeroMoney().Yen())
	})

	t.Run("positive ok", func(t *testing.T) {
		m, err := NewMoney(100)
		require.NoError(t, err)
		assert.Equal(t, 100, m.Yen())
	})

	t.Run("negative rejected", func(t *testing.T) {
		_, err := NewMoney(-1)
		assert.Error(t, err)
	})

	t.Run("equality by value", func(t *testing.T) {
		a := NewMoneyOrPanic(100)
		b := NewMoneyOrPanic(100)
		assert.True(t, a.Equals(b))
		assert.Equal(t, a, b) // VO は == も使える
	})

	t.Run("add returns new", func(t *testing.T) {
		a := NewMoneyOrPanic(100)
		b := NewMoneyOrPanic(50)
		c := a.Add(b)
		assert.Equal(t, 150, c.Yen())
		assert.Equal(t, 100, a.Yen()) // 元は変わらない
	})

	t.Run("multiply", func(t *testing.T) {
		a := NewMoneyOrPanic(100)
		c, err := a.Multiply(5)
		require.NoError(t, err)
		assert.Equal(t, 500, c.Yen())
	})

	t.Run("multiply by negative rejected", func(t *testing.T) {
		_, err := NewMoneyOrPanic(100).Multiply(-1)
		assert.Error(t, err)
	})
}

func TestLoanPeriod(t *testing.T) {
	t.Run("default is 14 days", func(t *testing.T) {
		assert.Equal(t, 14, DefaultLoanPeriod().Days())
	})

	t.Run("zero rejected", func(t *testing.T) {
		_, err := NewLoanPeriod(0)
		assert.Error(t, err)
	})

	t.Run("negative rejected", func(t *testing.T) {
		_, err := NewLoanPeriod(-1)
		assert.Error(t, err)
	})
}
