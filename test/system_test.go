package test

import (
	"slices"
	"testing"

	booking "lab6"
)

func TestRebookAfterCancellation(t *testing.T) {
	f := newFixture()
	start, end := at(12, 0), at(13, 0)
	first := f.create(t, "A", "u1", start, end)
	if err := f.service.Cancel(first.ID, "u1"); err != nil {
		t.Fatal(err)
	}
	if err := f.service.Cancel(first.ID, "u1"); err == nil {
		t.Fatal("second cancellation accepted")
	}
	second := f.create(t, "A", "u2", start, end)
	if first.ID == second.ID || f.get(t, first.ID).Status != booking.Cancelled || f.get(t, second.ID).Status != booking.Active {
		t.Fatalf("unexpected records after rebooking: %+v", f.service.List("A"))
	}
	if len(f.out.messages) != 2 {
		t.Fatalf("notifications: %+v", f.out.messages)
	}
}

func TestConflictInOneRoom(t *testing.T) {
	f := newFixture()
	first := f.create(t, "A", "u1", at(13, 0), at(14, 0))
	if _, err := f.service.Create("A", "u2", at(13, 30), at(14, 0)); err == nil {
		t.Fatal("overlap accepted")
	}
	other := f.create(t, "B", "u2", at(13, 30), at(14, 0))
	next := f.create(t, "A", "u2", at(14, 0), at(14, 30))
	roomsA, roomsB := f.service.List("A"), f.service.List("B")
	if len(roomsA) != 2 || len(roomsB) != 1 || roomsB[0] != other {
		t.Fatalf("A: %+v, B: %+v", roomsA, roomsB)
	}
	if !slices.Contains(roomsA, first) || !slices.Contains(roomsA, next) {
		t.Fatalf("room A: %+v", roomsA)
	}
	for _, b := range []booking.Booking{first, next, other} {
		if b.Status != booking.Active {
			t.Fatalf("not active: %+v", b)
		}
	}
	calls := f.out.messages
	if len(calls) != 3 || calls[0].BookingID != first.ID || calls[1].BookingID != other.ID || calls[2].BookingID != next.ID {
		t.Fatalf("notifications: %+v", calls)
	}
}

func TestForbiddenCancellations(t *testing.T) {
	f := newFixture()
	b := f.create(t, "A", "u1", at(11, 0), at(12, 0))
	for _, tc := range []struct {
		hour, minute int
		user         string
	}{
		{10, 59, "u2"}, {11, 0, "u1"}, {11, 1, "u1"},
	} {
		f.now = at(tc.hour, tc.minute)
		if err := f.service.Cancel(b.ID, tc.user); err == nil {
			t.Fatalf("cancel accepted for %s at %v", tc.user, f.now)
		}
		if f.get(t, b.ID).Status != booking.Active {
			t.Fatal("status changed after rejected cancellation")
		}
	}
}

func TestCorrectDuration(t *testing.T) {
	f := newFixture()
	if _, err := f.service.Create("A", "u1", at(15, 0), at(15, 29)); err == nil {
		t.Fatal("29-minute booking accepted")
	}
	if len(f.service.List("A")) != 0 || len(f.out.messages) != 0 {
		t.Fatal("rejected request had side effects")
	}
	b := f.create(t, "A", "u1", at(15, 0), at(15, 30))
	got := f.service.List("A")
	if len(got) != 1 || got[0] != b || b.Status != booking.Active || !b.Start.Equal(at(15, 0)) || !b.End.Equal(at(15, 30)) || len(f.out.messages) != 1 {
		t.Fatalf("bookings %+v, calls %+v", got, f.out.messages)
	}
}
