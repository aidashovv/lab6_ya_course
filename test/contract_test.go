package test

import (
	"testing"

	booking "lab6"
)

func TestRequiredValues(t *testing.T) {
	f := newFixture()
	b := f.create(t, "A", "u1", at(12, 0), at(13, 0))
	want := booking.Notification{UserID: b.UserID, BookingID: b.ID, RoomID: b.RoomID, Start: b.Start, End: b.End}
	if got := f.out.messages; len(got) != 1 || got[0] != want {
		t.Fatalf("notifications %+v, want [%+v]", got, want)
	}
}

func TestRecipientAndRoom(t *testing.T) {
	f := newFixture()
	f.create(t, "A", "u1", at(12, 0), at(13, 0))
	f.create(t, "B", "u2", at(12, 0), at(13, 0))
	got := f.out.messages
	if len(got) != 2 || got[0].UserID != "u1" || got[0].RoomID != "A" || got[1].UserID != "u2" || got[1].RoomID != "B" {
		t.Fatalf("recipients and rooms: %+v", got)
	}
}

func TestBookingID(t *testing.T) {
	f := newFixture()
	first := f.create(t, "A", "u1", at(12, 0), at(13, 0))
	second := f.create(t, "A", "u1", at(13, 0), at(14, 0))
	got := f.out.messages
	if first.ID == second.ID || len(got) != 2 || got[0].BookingID != first.ID || got[1].BookingID != second.ID {
		t.Fatalf("booking IDs %d, %d; calls %+v", first.ID, second.ID, got)
	}
}

func TestMeetingTime(t *testing.T) {
	f := newFixture()
	start, end := at(15, 10), at(15, 55)
	b := f.create(t, "A", "u1", start, end)
	got := f.out.messages
	if len(got) != 1 || !got[0].Start.Equal(start) || !got[0].End.Equal(end) || !b.Start.Equal(start) || !b.End.Equal(end) {
		t.Fatalf("booking %+v, calls %+v", b, got)
	}
}
