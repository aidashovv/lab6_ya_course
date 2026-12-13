package test

import (
	"testing"
	"time"

	booking "lab6"
)

func at(hour, minute int) time.Time {
	return time.Date(2026, 12, 7, hour, minute, 0, 0, time.UTC)
}

func TestStartBeforeEnd(t *testing.T) {
	for _, tc := range []struct {
		end  time.Time
		want bool
	}{{at(12, 30), true}, {at(12, 0), false}, {at(11, 30), false}} {
		if got := booking.Ordered(at(12, 0), tc.end); got != tc.want {
			t.Errorf("end %v: got %v, want %v", tc.end, got, tc.want)
		}
	}
}

func TestWorkingHours(t *testing.T) {
	for _, tc := range []struct {
		start, end time.Time
		want       bool
	}{
		{at(8, 0), at(8, 30), true}, {at(19, 30), at(20, 0), true},
		{at(7, 59), at(8, 29), false}, {at(19, 31), at(20, 1), false},
		{at(19, 30), at(20, 0).Add(time.Second), false},
		{at(19, 30), at(8, 30).AddDate(0, 0, 1), false},
	} {
		if got := booking.InWorkingHours(tc.start, tc.end); got != tc.want {
			t.Errorf("%v to %v: got %v, want %v", tc.start, tc.end, got, tc.want)
		}
	}
}

func TestDuration(t *testing.T) {
	for _, tc := range []struct {
		minutes int
		want    bool
	}{{29, false}, {30, true}, {120, true}, {121, false}} {
		if got := booking.ValidDuration(time.Duration(tc.minutes) * time.Minute); got != tc.want {
			t.Errorf("%d minutes: got %v, want %v", tc.minutes, got, tc.want)
		}
	}
}

func TestOverlap(t *testing.T) {
	for _, tc := range []struct {
		start, end time.Time
		want       bool
	}{
		{at(11, 30), at(12, 0), false}, {at(13, 0), at(13, 30), false},
		{at(12, 15), at(12, 45), true}, {at(12, 0), at(13, 0), true},
	} {
		if got := booking.Overlaps(at(12, 0), at(13, 0), tc.start, tc.end); got != tc.want {
			t.Errorf("%v to %v: got %v, want %v", tc.start, tc.end, got, tc.want)
		}
	}
}
