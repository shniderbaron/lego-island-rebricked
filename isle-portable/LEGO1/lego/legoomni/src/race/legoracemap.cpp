#include "legoracemap.h"

#include "define.h"
#include <SDL3/SDL_properties.h>
#include "legocontrolmanager.h"
#include "legovideomanager.h"
#include "legoworld.h"
#include "misc.h"
#include "mxcontrolpresenter.h"
#include "mxstillpresenter.h"
#include "mxutilities.h"

DECOMP_SIZE_ASSERT(LegoRaceMap, 0x1b4)

// FUNCTION: LEGO1 0x1005d0d0
// FUNCTION: BETA10 0x100ca2c0
LegoRaceMap::LegoRaceMap()
{
	m_mapEnabled = FALSE;
	m_stillPresenter = NULL;
	m_Map_Ctl = 0;
	ControlManager()->Register(this);
}

// FUNCTION: LEGO1 0x1005d2b0
// FUNCTION: BETA10 0x100ca48c
LegoRaceMap::~LegoRaceMap()
{
	ControlManager()->Unregister(this);
}

// FUNCTION: LEGO1 0x1005d310
// FUNCTION: BETA10 0x100ca543
void LegoRaceMap::ParseAction(char* p_extra)
{
	char value[256];

	if (KeyValueStringParse(value, g_mapLocator, p_extra)) {
		// variable name verified by BETA10 0x100ca5ac
		MxStillPresenter* p = (MxStillPresenter*) VideoManager()->GetPresenterByActionObjectName(value);

		assert(p);
		p->Enable(FALSE);
		m_stillPresenter = p;
	}

	if (KeyValueStringParse(value, g_mapGeometry, p_extra)) {
		char* token = strtok(value, g_parseExtraTokens);
		if (token != NULL) {
			m_worldXOffset = atof(token);
		}

		token = strtok(NULL, g_parseExtraTokens);
		if (token != NULL) {
			m_worldXScale = atof(token);
		}

		token = strtok(NULL, g_parseExtraTokens);
		if (token != NULL) {
			m_worldZOffset = atof(token);
		}

		token = strtok(NULL, g_parseExtraTokens);
		if (token != NULL) {
			m_worldZScale = atof(token);
		}

		token = strtok(NULL, g_parseExtraTokens);
		if (token != NULL) {
			m_screenXScale = atof(token);
		}

		token = strtok(NULL, g_parseExtraTokens);
		if (token != NULL) {
			m_screenYScale = atof(token);
		}

		token = strtok(NULL, g_parseExtraTokens);
		if (token != NULL) {
			m_screenXOffset = atof(token);
		}

		token = strtok(NULL, g_parseExtraTokens);
		if (token != NULL) {
			m_screenYOffset = atof(token);
		}
	}

	LegoWorld* currentWorld = CurrentWorld();

	if (currentWorld) {
		// STRING: LEGO1 0x100f67bc
		const char* mapCtl = "Map_Ctl";

		m_Map_Ctl = (MxControlPresenter*) currentWorld->Find("MxControlPresenter", mapCtl);
		assert(m_Map_Ctl);
	}
}

// FUNCTION: LEGO1 0x1005d4b0
// FUNCTION: BETA10 0x100ca849
void LegoRaceMap::UpdateMapLocatorPosition()
{
	auto props = SDL_GetGlobalProperties();
	const int course = (int)SDL_GetNumberProperty(props,"view.racing",0);
	if (m_stillPresenter && (m_mapEnabled || course) && m_worldXScale && m_worldZScale) {
		short xPos = (GetWorldPosition()[0] - m_worldXOffset) / m_worldXScale * m_screenXScale;
		short yPos = (GetWorldPosition()[2] - m_worldZOffset) / m_worldZScale * m_screenYScale;

		if (m_mapEnabled) m_stillPresenter->SetPosition(xPos + m_screenXOffset, m_screenYOffset - yPos);
		if (!course || !m_stillPresenter->GetAction()) return;
		const auto id=m_stillPresenter->GetAction()->GetObjectId();
		const bool jet=course==1;
		const int pin=jet?(id==48?0:id==27?1:id==33?2:-1):(id==105?0:id==88?1:id==68?2:-1);
		if(pin<0)return;
		// Reproject the original locator centers onto the map's inset UV rectangle.
		const float x=xPos+m_screenXOffset-(jet?393.f:362.f), y=m_screenYOffset-yPos-(jet?177.f:212.f);
		const float u=jet?(x-13.f+5.f*y/110.f)/148.f:(x-7.f+2.f*y/100.f)/136.f;
		const float v=jet?(y-9.f-6.f*u)/(98.f+7.f*u):(y-6.f-6.f*u)/95.f;
		SDL_SetFloatProperty(props,pin==0?"dash.u0":pin==1?"dash.u1":"dash.u2",u);
		SDL_SetFloatProperty(props,pin==0?"dash.v0":pin==1?"dash.v1":"dash.v2",v);
	}
}

// FUNCTION: LEGO1 0x1005d550
// FUNCTION: BETA10 0x100ca92d
MxLong LegoRaceMap::Notify(MxParam& p_param)
{
	if (!m_stillPresenter) {
		return 1;
	}

	MxNotificationParam& param = (MxNotificationParam&) p_param;

	if (param.GetNotification() == c_notificationControl &&
		m_Map_Ctl->GetAction()->GetObjectId() == ((LegoControlManagerNotificationParam&) p_param).m_clickedObjectId) {

		if (((LegoControlManagerNotificationParam&) p_param).m_enabledChild == 1) {
			m_mapEnabled = TRUE;
			UpdateMapLocatorPosition();
			m_stillPresenter->Enable(TRUE);
		}
		else {
			m_mapEnabled = FALSE;
			m_stillPresenter->Enable(FALSE);
		}
		SDL_SetBooleanProperty(SDL_GetGlobalProperties(),"dash.open",m_mapEnabled!=FALSE);
	}

	return 1;
}
