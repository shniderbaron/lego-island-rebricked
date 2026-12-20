#include "doors.h"

#include "legopathboundary.h"
#include "misc.h"
#include "mxmisc.h"
#include "mxtimer.h"
#include "roi/legoroi.h"
#include "tgl/tglvector.h"

#include <SDL3/SDL_stdinc.h>
#include <assert.h>

DECOMP_SIZE_ASSERT(Doors, 0x1f8)

// GLOBAL: LEGO1 0x100d8e7c
// GLOBAL: BETA10 0x101b954c
const MxFloat g_timeMoving = 1000.0f;

// GLOBAL: LEGO1 0x100d8e80
// GLOBAL: BETA10 0x101b9550
const MxFloat g_timeOpened = 4000.0f;

// GLOBAL: LEGO1 0x100d8e84
// GLOBAL: BETA10 0x101b9554
const MxFloat g_totalTime = 6000.0f; // = g_timeMoving + g_totalTime + g_timeMoving

// FUNCTION: LEGO1 0x10066100
// FUNCTION: BETA10 0x10026850
MxResult Doors::HitActor(LegoPathActor* p_actor, MxBool p_bool)
{
	assert(m_ltDoor && m_rtDoor);

	if (m_state == e_closed) {
		m_state = e_cycling;
		m_hitTime = Timer()->GetTime();
	}

	return m_angle < 0.001 ? SUCCESS : FAILURE;
}

// FUNCTION: LEGO1 0x10066190
// FUNCTION: BETA10 0x1002696b
MxFloat Doors::CalculateAngle(float p_time)
{
	MxFloat timeSinceHit;

	timeSinceHit = p_time - m_hitTime;

	if (timeSinceHit <= 0.0f) {
		return 0.0f;
	}

	if (timeSinceHit <= g_timeMoving) {
		return timeSinceHit * 1.570796 / g_timeMoving;
	}
	else if (timeSinceHit <= g_timeMoving + g_timeOpened) {
		return 1.570796012878418; // Pi / 2
	}
	else if (timeSinceHit <= g_totalTime) {
		return (1.0 - ((timeSinceHit - g_timeOpened) - g_timeMoving) / g_timeMoving) * 1.570796;
	}

	return 0.0f;
}

// FUNCTION: LEGO1 0x10066250
// FUNCTION: BETA10 0x10026a45
void Doors::Animate(float p_time)
{
	assert(m_ltDoor && m_rtDoor);

	// The race has more than one car in view. Keep the scripted collision
	// angle and six-second cycle, but lead the two rendered leaves using
	// the closest car's distance to the actual opening between the pivots.
	m_roi->SetVisibility(m_boundary->GetVisibility());
	if (m_state == e_none) {
		m_ltDoorOriginalLocal = m_ltDoor->GetLocal2World();
		m_rtDoorOriginalLocal = m_rtDoor->GetLocal2World();
		m_actorState = c_initial;
		m_state = e_closed;
	}
	if (m_state == e_cycling) {
		m_angle = CalculateAngle(p_time);
		if (m_hitTime + g_totalTime < p_time) {
			m_state = e_closed;
			m_actorState = c_initial;
			m_angle = 0;
		}
	}
	float travel = 0;
	const auto& l=m_ltDoorOriginalLocal[3];
	const auto& r=m_rtDoorOriginalLocal[3];
	const float ax=r[0]-l[0], az=r[2]-l[2];
	const float span=SDL_sqrtf(ax*ax+az*az);
	auto approach=[&](LegoROI* object) {
		if (!object || span<.1f) return;
		const auto& p=object->GetWorldPosition();
		const float x=p[0]-(l[0]+r[0])*.5f, z=p[2]-(l[2]+r[2])*.5f;
		if (SDL_fabsf(p[1]-l[1])>4.5f || SDL_fabsf(x*ax+z*az)>span*(span*.5f+.9f))return;
		// The leading car can trip the broad collision sphere while
        // the camera is still about 12 units outside the plane. Complete
        // the visual swing by then, even at 30 world units per second.
        float u=SDL_clamp((28.f-SDL_fabsf(x*az-z*ax)/span)/15.5f,0.f,1.f);
		travel=SDL_max(travel,u*u*(3.f-2.f*u));
	};
	approach(FindROI("rcgreen"));
	approach(FindROI("rcblack"));
	if (auto* player=UserActor())approach(player->GetROI());
	// Once contact has fired, the legacy angle catches up over a second.
	// Don't pull the leaves shut behind the leader during that interval.
	if(m_state==e_cycling && p_time-m_hitTime<=g_timeMoving){
        // A car that hits from the side may never enter the lead corridor.
        const float u=SDL_clamp((p_time-m_hitTime)/225.f,0.f,1.f);
        travel=SDL_max(travel,u*u*(3.f-2.f*u));
    }
	float angle=SDL_max(m_angle,travel*1.57079633f);
	auto pose=[&](LegoROI* leaf,MxMatrix& closed,float swing) {
		MxMatrix transform(closed);
		Vector3 position(transform[3]);
		position.Clear();
		transform.RotateY(swing);
		position=closed[3];
		leaf->SetLocal2World(transform);
		leaf->WrappedUpdateWorldData();
	};
	pose(m_ltDoor,m_ltDoorOriginalLocal,-angle);
	pose(m_rtDoor,m_rtDoorOriginalLocal,angle);
}

// FUNCTION: LEGO1 0x100664e0
// FUNCTION: BETA10 0x10026ceb
void Doors::ParseAction(char* p_extra)
{
	LegoPathActor::ParseAction(p_extra);

	assert(m_ltDoor == NULL && m_rtDoor == NULL);
	assert(m_roi);
	// clang-format off
	assert(!strncmp( m_roi->GetName(), "rcdor", 5 ));
	// clang-format on

	const CompoundObject* comp = m_roi->GetComp();

	for (CompoundObject::const_iterator it = comp->begin(); it != comp->end(); it++) {
		LegoROI* roi = (LegoROI*) *it;

		if (roi && (!SDL_strncasecmp(roi->GetName(), "dor-lt", 6) || !SDL_strncasecmp(roi->GetName(), "dor-sl", 6))) {
			m_ltDoor = roi;
		}
		else if (roi && (!SDL_strncasecmp(roi->GetName(), "dor-rt", 6) || !SDL_strncasecmp(roi->GetName(), "dor-sr", 6))) {
			m_rtDoor = roi;
		}
	}

	assert(m_ltDoor && m_rtDoor);
}
