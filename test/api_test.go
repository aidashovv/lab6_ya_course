package test

import (
	"testing"
	"time"

	booking "lab6"
)

type recorder struct {
	messages []booking.Notification
}

func (r *recorder) Notify(n booking.Notification) {
	r.messages = append(r.messages, n)
}

type fixture struct {
	service *booking.Service
	now     time.Time
	out     recorder
}

func newFixture() *fixture {
	f := &fixture{now: at(9, 0)}
	f.service = booking.NewService([]string{"A", "B"}, &f.out, func() time.Time { return f.now })
	return f
}

func (f *fixture) create(t *testing.T, room, user string, start, end time.Time) booking.Booking {
	t.Helper()
	b, err := f.service.Create(room, user, start, end)
	if err != nil {
		t.Fatalf("Create: %v", err)
	}
	return b
}

func (f *fixture) get(t *testing.T, id int) booking.Booking {
	t.Helper()
	b, err := f.service.Get(id)
	if err != nil {
		t.Fatalf("Get(%d): %v", id, err)
	}
	return b
}

func TestCreate(t *testing.T) {
	f := newFixture()
	start, end := at(11, 15), at(12, 0)
	b := f.create(t, "A", "u1", start, end)
	got := f.get(t, b.ID)
	want := booking.Booking{ID: b.ID, RoomID: "A", UserID: "u1", Start: start, End: end, Status: booking.Active}
	if got != want || b != want || len(f.out.messages) != 1 {
		t.Fatalf("created %+v, stored %+v, calls %d", b, got, len(f.out.messages))
	}
}

func TestFindCancelledByID(t *testing.T) {
	f := newFixture()
	first := f.create(t, "A", "u1", at(11, 0), at(12, 0))
	f.create(t, "B", "u2", at(11, 0), at(12, 0))
	if err := f.service.Cancel(first.ID, "u1"); err != nil {
		t.Fatal(err)
	}
	first.Status = booking.Cancelled
	if got := f.get(t, first.ID); got != first {
		t.Fatalf("got %+v, want %+v", got, first)
	}
}

func TestRoomList(t *testing.T) {
	f := newFixture()
	if got := f.service.List("B"); len(got) != 0 {
		t.Fatalf("initial list: %+v", got)
	}
	f.create(t, "A", "u1", at(11, 0), at(12, 0))
	f.create(t, "A", "u1", at(12, 0), at(13, 0))
	b := f.create(t, "B", "u1", at(11, 0), at(12, 0))
	if got := f.service.List("B"); len(got) != 1 || got[0] != b {
		t.Fatalf("room B: %+v", got)
	}
}

func TestCancelOwnFutureBooking(t *testing.T) {
	f := newFixture()
	b := f.create(t, "A", "u1", at(9, 30), at(10, 0))
	if b.Status != booking.Active {
		t.Fatalf("initial status %v", b.Status)
	}
	if err := f.service.Cancel(b.ID, "u1"); err != nil {
		t.Fatal(err)
	}
	b.Status = booking.Cancelled
	if got := f.get(t, b.ID); got != b {
		t.Fatalf("got %+v, want %+v", got, b)
	}
}
