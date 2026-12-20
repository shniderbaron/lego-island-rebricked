#include "legovideomanager.h"
#include "isle.h"
#include "legogamestate.h"
#include "legoactors.h"
#include "isle_actions.h"
#include "scripts.h"
#include "legocharactermanager.h"
#include "legopathactor.h"
#include "roadcontrols.h"
#include <miniwin/TownTraffic.h>
#include <miniwin/RoomControls.h>
#include "legocontrolmanager.h"
#include <SDL3/SDL_properties.h>

#include "3dmanager/lego3dmanager.h"
#include "legoinputmanager.h"
#include "legomain.h"
#include "misc.h"
#include "mxdirectx/legodxinfo.h"
#include "mxdirectx/mxdirect3d.h"
#include "mxdirectx/mxstopwatch.h"
#include "mxdisplaysurface.h"
#include "realtime/matrix4d.inl.h"
#include "realtime/vectorlength.inl.h"
#include "mxgeometry/mxmatrix.h"
#include "mxmisc.h"
#include "mxpalette.h"
#include "mxregion.h"
#include "mxtimer.h"
#include "mxdsaction.h"
#include "mxtransitionmanager.h"
#include "realtime/realtime.h"
#include "realtime/realtimeview.h"
#include "roi/legoroi.h"
#include "tgl/d3drm/tglimpl.h"
#include "viewmanager/viewroi.h"

#include <SDL3/SDL_log.h>
#include <SDL3/SDL_stdinc.h>
#include <assert.h>
#include <stdio.h>

DECOMP_SIZE_ASSERT(LegoVideoManager, 0x590)
DECOMP_SIZE_ASSERT(MxStopWatch, 0x18)
DECOMP_SIZE_ASSERT(MxFrequencyMeter, 0x20)

// FUNCTION: LEGO1 0x1007aa20
// FUNCTION: BETA10 0x100d5a00
LegoVideoManager::LegoVideoManager()
{
	m_renderer = NULL;
	m_3dManager = NULL;
	m_viewROI = NULL;
	m_direct3d = NULL;
	m_unk0xe6 = FALSE;
	memset(m_unk0x78, 0, sizeof(m_unk0x78));
	m_unk0x78[0] = 0x6c;
	m_phonemeRefList = NULL;
	m_isFullscreenMovie = FALSE;
	m_savedPalette = NULL;
	m_stopWatch = NULL;
	m_drawCursor = FALSE;
	m_cursorX = m_cursorY;
	m_cursorYCopy = m_cursorY;
	m_cursorXCopy = m_cursorY;
	m_cursorSurface = NULL;
	m_fullScreenMovie = FALSE;
	m_drawFPS = FALSE;
	m_fpsSurface = NULL;
	m_arialFont = NULL;
	m_mode2d = FALSE;
	m_throttleFrameRate = FALSE;
	m_paused = FALSE;
	m_camera = NULL;
	m_appdata = NULL;
}

// FUNCTION: LEGO1 0x1007ab40
// FUNCTION: BETA10 0x100d5b57
LegoVideoManager::~LegoVideoManager()
{
	Destroy();
	delete m_savedPalette;
}

// FUNCTION: LEGO1 0x1007abb0
// FUNCTION: BETA10 0x100d5c31
MxResult LegoVideoManager::CreateDirect3D()
{
	if (!m_direct3d) {
		m_direct3d = new MxDirect3D;
	}

	return m_direct3d ? SUCCESS : FAILURE;
}

// FUNCTION: LEGO1 0x1007ac40
// FUNCTION: BETA10 0x100d5cf4
MxResult LegoVideoManager::Create(MxVideoParam& p_videoParam, MxU32 p_frequencyMS, MxBool p_createThread)
{
	MxResult result = FAILURE;
	MxBool paletteCreated = FALSE;
	MxS32 r = -1;
	MxDriver* pdd = NULL;
	Direct3DDeviceInfo* pd3d = NULL;
	LegoDeviceEnumerate deviceEnumerate;
	Mx3DPointFloat posVec(0.0, 1.25, -50.0);
	Mx3DPointFloat dirVec(0.0, 0.0, 1.0);
	Mx3DPointFloat upVec(0.0, 1.0, 0.0);
	MxMatrix outMatrix;
	HWND hwnd = MxOmni::GetInstance()->GetWindowHandle();
	MxS32 bits = p_videoParam.Flags().Get16Bit() ? 16 : 8;

	if (!p_videoParam.GetPalette()) {
		MxPalette* palette = new MxPalette;
		p_videoParam.SetPalette(palette);

		if (!p_videoParam.GetPalette()) {
			SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "MxPalette::GetPalette returned NULL palette");
			goto done;
		}
		paletteCreated = TRUE;
	}

	PALETTEENTRY paletteEntries[256];
	p_videoParam.GetPalette()->GetEntries(paletteEntries);

	if (CreateDirect3D() != SUCCESS) {
		SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "::CreateDirect3D failed");
		goto done;
	}

	if (deviceEnumerate.DoEnumerate(hwnd) != SUCCESS) {
		SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "LegoDeviceEnumerate::DoEnumerate failed");
		goto done;
	}

	if (p_videoParam.GetDeviceName()) {
		r = deviceEnumerate.ParseDeviceName(p_videoParam.GetDeviceName());
		if (r >= 0) {
			if ((r = deviceEnumerate.GetDevice(r, pdd, pd3d)) != SUCCESS) {
				r = -1;
			}
		}
	}

	if (r < 0) {
		deviceEnumerate.FilterUnsupportedDevices();
		r = deviceEnumerate.GetBestDevice();
		assert(r >= 0);
		r = deviceEnumerate.GetDevice(r, pdd, pd3d);
		assert(r >= 0 && pdd && pd3d);
	}

	m_direct3d->SetDevice(deviceEnumerate, pdd, pd3d);

	if (pd3d->m_HWDesc.dcmColorModel == D3DCOLOR_NONE && pd3d->m_HELDesc.dcmColorModel != D3DCOLOR_RGB) {
		p_videoParam.Flags().SetLacksLightSupport(TRUE);
	}
	else {
		p_videoParam.Flags().SetLacksLightSupport(FALSE);
	}

	ViewROI::SetLightSupport(p_videoParam.Flags().GetLacksLightSupport() == FALSE);

	if (!m_direct3d->Create(
			hwnd,
			p_videoParam.Flags().GetFullScreen(),
			p_videoParam.Flags().GetFlipSurfaces(),
			p_videoParam.Flags().GetBackBuffers() == FALSE,
			p_videoParam.GetRect().GetWidth(),
			p_videoParam.GetRect().GetHeight(),
			bits,
			paletteEntries,
			sizeof(paletteEntries) / sizeof(paletteEntries[0])
		)) {
		SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "MxDirect3D::Create failed");
		goto done;
	}

	if (MxVideoManager::VTable0x28(
			p_videoParam,
			m_direct3d->DirectDraw(),
			m_direct3d->Direct3D(),
			m_direct3d->FrontBuffer(),
			m_direct3d->BackBuffer(),
			m_direct3d->Clipper(),
			p_frequencyMS,
			p_createThread
		) != SUCCESS) {
		SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "MxVideoManager::VTable0x28 failed");
		goto done;
	}

	m_renderer = Tgl::CreateRenderer();

	if (!m_renderer) {
		SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "Tgl::CreateRenderer failed");
		goto done;
	}

	m_3dManager = new Lego3DManager;

	if (!m_3dManager) {
		SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "Lego3DManager::Lego3DManager failed");
		goto done;
	}

	Lego3DManager::CreateStruct createStruct;
	memset(&createStruct, 0, sizeof(createStruct));
	createStruct.m_hWnd = LegoOmni::GetInstance()->GetWindowHandle();
	createStruct.m_pDirectDraw = m_pDirectDraw;
	createStruct.m_pFrontBuffer = m_displaySurface->GetDirectDrawSurface1();
	createStruct.m_pBackBuffer = m_displaySurface->GetDirectDrawSurface2();
	createStruct.m_pPalette = m_videoParam.GetPalette()->CreateNativePalette();
	createStruct.m_isFullScreen = FALSE;
	createStruct.m_isWideViewAngle = m_videoParam.Flags().GetWideViewAngle();
	createStruct.m_direct3d = m_direct3d->Direct3D();
	createStruct.m_d3dDevice = m_direct3d->Direct3DDevice();

	if (!m_3dManager->Create(createStruct)) {
		SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "Lego3DManager::Create failed");
		goto done;
	}

	ViewLODList* pLODList;

	if (ConfigureD3DRM() != SUCCESS) {
		SDL_LogError(SDL_LOG_CATEGORY_APPLICATION, "LegoVideoManager::ConfigureD3DRM failed");
		goto done;
	}

	pLODList = m_3dManager->GetViewLODListManager()->Create("CameraROI", 1);
	m_viewROI = new TimeROI(m_renderer, pLODList, Timer()->GetTime());
	pLODList->Release();

	CalcLocalTransform(posVec, dirVec, upVec, outMatrix);
	m_viewROI->WrappedSetLocal2WorldWithWorldDataUpdate(outMatrix);

	m_3dManager->Add(*m_viewROI);
	m_3dManager->SetPointOfView(*m_viewROI);

	m_phonemeRefList = new LegoPhonemeList;
	assert(m_phonemeRefList);
	SetRender3D(FALSE);
	m_stopWatch = new MxStopWatch;
	m_stopWatch->Start();

	result = SUCCESS;

done:
	if (paletteCreated) {
		delete p_videoParam.GetPalette();
		p_videoParam.SetPalette(NULL);
	}

	return result;
}

// FUNCTION: LEGO1 0x1007b5e0
// FUNCTION: BETA10 0x100d6816
void LegoVideoManager::Destroy()
{
	if (m_camera != NULL) {
		m_camera->Release();
		m_camera = NULL;
	}

	if (m_cursorSurface != NULL) {
		m_cursorSurface->Release();
		m_cursorSurface = NULL;
	}

	if (m_fpsSurface != NULL) {
		m_fpsSurface->Release();
		m_fpsSurface = NULL;
	}

	if (m_arialFont != NULL) {
		DeleteObject(m_arialFont);
		m_arialFont = NULL;
	}

	delete m_renderer;

	if (m_viewROI != NULL) {
		if (m_3dManager != NULL) {
			m_3dManager->Remove(*m_viewROI);
		}

		delete m_viewROI;
	}

	delete m_3dManager;
	MxVideoManager::Destroy();

	if (m_direct3d != NULL) {
		delete m_direct3d;
		m_direct3d = NULL;
	}

	delete m_phonemeRefList;
	delete m_stopWatch;
}

// FUNCTION: LEGO1 0x1007b6a0
void LegoVideoManager::MoveCursor(MxS32 p_cursorX, MxS32 p_cursorY)
{
	m_cursorX = p_cursorX;
	m_cursorY = p_cursorY;

	if (640 < p_cursorX) {
		m_cursorX = 640;
	}

	if (480 < p_cursorY) {
		m_cursorY = 480;
	}
}

// FUNCTION: LEGO1 0x1007b6f0
void LegoVideoManager::ToggleFPS(MxBool p_visible)
{
	if (p_visible && !m_drawFPS) {
		m_drawFPS = TRUE;
		m_fpsFrameCount = 1.0;
		m_fpsLastTime = Timer()->GetTime();
	}
	else {
		m_drawFPS = p_visible;
	}
}

// FUNCTION: LEGO1 0x1007b770
// STUB: BETA10 0x100d69cc
MxResult LegoVideoManager::Tickle()
{
    // The fixed lens keeps the 640 x 480 interaction plane of the room.
    bool fixedFrame = false;
    RoomControls::aimProbe()=nullptr;
    auto gameProps=SDL_GetGlobalProperties();
    SDL_SetNumberProperty(gameProps,"objective.stage",0);
    // The viewmodel is fed only by active presenters on this frame.
    // No action or control is disabled, including the skateboard exit.
    RoomControls::skating()={};
    RoomControls::bicycle()={};
    RoomControls::bicycle().motorcycle=UserActor() && UserActor()->IsA("Motorcycle");
    auto& road=RoomControls::road();
    road={};
    SDL_SetBooleanProperty(gameProps,"view.cycling",false);
    SDL_SetBooleanProperty(gameProps,"view.motorcycling",false);
    SDL_SetBooleanProperty(gameProps,"view.skating",UserActor() && UserActor()->IsA("SkateBoard"));
    SDL_SetNumberProperty(gameProps,"view.carry",0);
    SDL_SetBooleanProperty(gameProps,"view.heldDrawn",false);
    int cockpit=0;
    if(GameState()){
        auto area=GameState()->m_currentArea;
        if(area==LegoGameState::e_helicopterLanded || area==LegoGameState::e_helicopterTakenOff ||
           area==LegoGameState::e_helicopterLandedAct3 || area==LegoGameState::e_helicopterTakenOffAct3 ||
           area==LegoGameState::e_copter)cockpit=3;
        if(area==LegoGameState::e_jetski)cockpit=1;
        // A mission can change areas while the driver stays seated. The
        // mounted actor is authoritative, including a hooked-up tow truck.
        auto* driver=UserActor();
        if(driver && driver->IsA("DuneBuggy"))road.vehicle=RoomControls::Road::buggy;
        else if(driver && driver->IsA("Ambulance"))road.vehicle=RoomControls::Road::ambulance;
        else if(driver && driver->IsA("TowTrack"))road.vehicle=RoomControls::Road::tow;
        if(road.vehicle)cockpit=road.vehicle;
        SDL_SetNumberProperty(gameProps,"view.actor",GameState()->GetActorId());
    }
    SDL_SetNumberProperty(gameProps,"view.cockpit",cockpit);
    if (GameState()) {
        switch (GameState()->m_currentArea) {
        case LegoGameState::e_infomain: case LegoGameState::e_infodoor:
        case LegoGameState::e_elevbott:
        case LegoGameState::e_regbook:
        case LegoGameState::e_infoscor: case LegoGameState::e_histbook:
        case LegoGameState::e_garage: case LegoGameState::e_garadoor:
        case LegoGameState::e_hospital: case LegoGameState::e_police:
        case LegoGameState::e_polidoor: case LegoGameState::e_jukeboxw:
        case LegoGameState::e_copterbuild: case LegoGameState::e_dunecarbuild:
        case LegoGameState::e_jetskibuild: case LegoGameState::e_racecarbuild:
            fixedFrame = true; break;
        default: break;
        }
    }
    SDL_SetBooleanProperty(SDL_GetGlobalProperties(),"isle.fixed",fixedFrame);
    // These four overlays are open windows into the active Isle
    // world. Keep the original LCAMZI cameras, game clock and traffic.
    int lookout=0;
    if(GameState() && !m_fullScreenMovie){
        switch(GameState()->m_currentArea){
        case LegoGameState::e_observe: lookout=4;break;
        case LegoGameState::e_seaview: lookout=5;break;
        case LegoGameState::e_elevopen: lookout=6;break;
        case LegoGameState::e_elevdown: lookout=7;break;
        default:break;
        }
    }
    SDL_SetNumberProperty(gameProps,"room.lookout",lookout);
    SDL_SetBooleanProperty(gameProps,"room.windows",lookout || (GameState() &&
        (GameState()->m_currentArea==LegoGameState::e_garadoor || GameState()->m_currentArea==LegoGameState::e_polidoor)));
    SDL_SetBooleanProperty(gameProps,"room.transition",TransitionManager() &&
        TransitionManager()->GetTransitionType()!=MxTransitionManager::e_idle);
    SDL_SetNumberProperty(SDL_GetGlobalProperties(),"view.racing", !GameState()?0:
        GameState()->m_currentArea==LegoGameState::e_jetrace?1:
        GameState()->m_currentArea==LegoGameState::e_carrace?2:0);
    SDL_SetBooleanProperty(SDL_GetGlobalProperties(),"isle.race",
        GameState() && GameState()->m_currentArea==LegoGameState::e_carrace);
#ifndef BETA10
	if (m_throttleFrameRate && !m_videoParam.Flags().GetFlipSurfaces() &&
		TransitionManager()->GetTransitionType() == MxTransitionManager::e_idle) {
		Sleep(30);
	}
#endif

	m_stopWatch->Stop();
	m_elapsedSeconds = m_stopWatch->ElapsedSeconds();
	m_stopWatch->Reset();
	m_stopWatch->Start();

	m_direct3d->RestoreSurfaces();

	SortPresenterList();

	MxPresenter* presenter;
	MxPresenterListCursor cursor(m_presenters);

	while (cursor.Next(presenter)) {
		presenter->Tickle();
	}

	if (m_render3d && !m_paused) {
		m_3dManager->GetLego3DView()->GetView()->Clear();
	}

	MxRect32 rect(0, 0, m_videoParam.GetRect().GetWidth() - 1, m_videoParam.GetRect().GetHeight() - 1);
	InvalidateRect(rect);

	if (!m_paused && (m_render3d || m_mode2d)) {
		cursor.Reset();

        int room=0;
        if(GameState())switch(GameState()->m_currentArea){
        case LegoGameState::e_hospital: room=1;break;
        case LegoGameState::e_garage: room=2;break;
        case LegoGameState::e_infomain: room=3;break;
        case LegoGameState::e_observe: room=4;break;
        case LegoGameState::e_seaview: room=5;break;
        case LegoGameState::e_elevopen: room=6;break;
        case LegoGameState::e_elevdown: room=7;break;
        case LegoGameState::e_elevride: case LegoGameState::e_elevride2: room=8;break;
        case LegoGameState::e_elevbott: room=9;break;
        case LegoGameState::e_infodoor: room=10;break;
        case LegoGameState::e_dunecarbuild: room=11;break;
        case LegoGameState::e_racecarbuild: room=12;break;
        case LegoGameState::e_jetskibuild: room=13;break;
        case LegoGameState::e_copterbuild: room=14;break;
        case LegoGameState::e_police: room=15;break;
        case LegoGameState::e_infoscor: room=16;break;
        case LegoGameState::e_histbook: room=17;break;
        case LegoGameState::e_regbook: room=18;break;
        case LegoGameState::e_jukeboxw: room=19;break;
        case LegoGameState::e_polidoor: room=20;break;
        case LegoGameState::e_garadoor: room=21;break;
        default: break;
        }
        RoomControls controls;
        if(room){
            controls.room=room;
            controls.pointerX=int(SDL_GetNumberProperty(gameProps,"room.x",-1));
            controls.pointerY=int(SDL_GetNumberProperty(gameProps,"room.y",-1));
            controls.held=SDL_GetBooleanProperty(gameProps,"room.press",false);
            if(InputManager() && InputManager()->GetControlManager())
                InputManager()->GetControlManager()->DescribeRoom(controls);
        }
        auto put=[&](MxPresenter* p){
            if(room){
                controls.sprite=p->GetAction()?int(p->GetAction()->GetObjectId()):-1;
                SDL_SetPointerProperty(gameProps,"room.frame",&controls);
            }
            // Only the background itself. Controls and animated characters are separate presenters.
            const bool decorate=room && p->GetDisplayZ()==((room>=4&&room<=8)||room>=20?-10:10);
            if(decorate)SDL_SetNumberProperty(gameProps,"isle.room",room);
            auto* action=p->GetAction();
            int grip=0;
            bool bike=false, moto=false;
            const RoadControls::Binding* roadSprite=nullptr;
            if(!room && !m_mode2d && action && g_isleScript && action->GetAtomId()==*g_isleScript){
                if(road.vehicle)roadSprite=RoadControls::sprite(action->GetObjectId());
                switch(action->GetObjectId()){
                case IsleScript::c_BikeDashboard_Bitmap:
                case IsleScript::c_BikeArms_Mask_Bitmap:
                case IsleScript::c_BikeHornUp_Bitmap:
                case IsleScript::c_BikeHornDown:
                case IsleScript::c_BikeHornDown_Bitmap:
                case IsleScript::c_BikeInfoUp_Bitmap:
                case IsleScript::c_BikeInfoDown_Bitmap: bike=true;break;
                case IsleScript::c_MotoBikeDashboard_Bitmap:
                case IsleScript::c_MotoBikeArms_Mask_Bitmap:
                case IsleScript::c_MotoBikeInfoUp_Bitmap:
                case IsleScript::c_MotoBikeInfoDown_Bitmap:
                case IsleScript::c_MotoBikeSpeedMeter:
                case IsleScript::c_MotoBikeFuelMeter: moto=true;break;
                case IsleScript::c_SkatePizza_Bitmap: grip=1;break;
                case IsleScript::c_SkateArms_Mask_Bitmap_236:
                case IsleScript::c_SkateArms_Mask_Bitmap_237: grip=2;break;
                }
            }
            if(grip)SDL_SetNumberProperty(gameProps,"view.skateSprite",grip);
            if(bike)SDL_SetBooleanProperty(gameProps,"view.bikeSprite",true);
            if(moto)SDL_SetBooleanProperty(gameProps,"view.motoSprite",true);
            if(roadSprite)SDL_SetNumberProperty(gameProps,"view.roadSprite",roadSprite->vehicle);
            p->PutData();
            if(roadSprite)SDL_ClearProperty(gameProps,"view.roadSprite");
            if(moto)SDL_ClearProperty(gameProps,"view.motoSprite");
            if(bike)SDL_ClearProperty(gameProps,"view.bikeSprite");
            if(grip)SDL_ClearProperty(gameProps,"view.skateSprite");
            if(decorate)SDL_SetNumberProperty(gameProps,"isle.room",0);
            if(room)SDL_ClearProperty(gameProps,"room.frame");
        };
		while (cursor.Next(presenter) && presenter->GetDisplayZ() >= 0) {
			put(presenter);
		}

		if (!m_mode2d) {
			// Read live characters after the animation presenters have applied
			// their poses. Never call GetActorROI here: it acquires a reference,
			// and can create an actor or change its place in the draw list.
			auto* fleet = static_cast<Town::Fleet*>(SDL_GetPointerProperty(gameProps, "town.traffic", nullptr));
			if (fleet) {
				fleet->beginActors();
				auto* manager = CharacterManager();
				if (manager && fleet->active && !fixedFrame && !SDL_GetNumberProperty(gameProps, "view.racing", 0)) {
					auto* player = UserActor() ? UserActor()->GetROI() : nullptr;
					const MxU32 count = manager->GetNumActors();
					for (MxU32 id = 0; id < count; ++id) {
						const char* name = manager->GetActorName(id);
						if (!name || !manager->Exists(name)) continue;
						auto* info = manager->GetActorInfo(name);
						auto* actor = info ? info->m_roi : nullptr;
						if (!actor || actor == player || !actor->GetVisibility()) continue;
						auto* body = actor->FindChildROI("body", actor);
						if (!body || !body->GetVisibility()) continue;
						const float* pos = body->GetWorldPosition();
						fleet->observeActor(id, pos[0], pos[1], pos[2]);
					}
				}
			}
            if (SDL_GetBooleanProperty(gameProps,"isle.race",false)) {
                // Read the applied pose just before drawing. Never create or advance an actor here.
                static float lights[6][4];
                SDL_memset(lights,0,sizeof(lights));
                const char* const ghosts[]={"ghost","ghost01","ghost02","ghost03","ghost04","ghost05"};
                int count=0;
                for(auto* name:ghosts) {
                    auto* actor=FindROI(name);
                    if(!actor||!actor->GetVisibility())continue;
                    auto* hat=actor->FindChildROI("infohat",actor);
                    if(hat&&!hat->GetVisibility())continue;
                    const auto& pose=(hat?hat:actor)->GetLocal2World();
                    for(int i=0;i<3;++i)lights[count][i]=pose[3][i]+(hat?-.63f:.83f)*pose[1][i];
                    lights[count++][3]=1.f;
                }
                SDL_SetPointerProperty(gameProps,"race.spirits",lights);
            }
            // Re-evaluate the disc's LODs on this view only. Lower quality
            // profiles retain their own budgets. Restore before drawing the UI.
            float ox=0,oy=0,oz=0;
            int stage=0;
            if(!fixedFrame && !lookout && !SDL_GetBooleanProperty(gameProps,"room.transition",false)
                && GetIslandObjective(ox,oy,oz,stage)){
                SDL_SetFloatProperty(gameProps,"objective.x",ox);
                SDL_SetFloatProperty(gameProps,"objective.y",oy);
                SDL_SetFloatProperty(gameProps,"objective.z",oz);
                SDL_SetNumberProperty(gameProps,"objective.stage",stage);
            }
            const float quality=RealtimeView::GetUserMaxLOD();
            const bool islandView=!fixedFrame && !SDL_GetBooleanProperty(gameProps,"isle.race",false);
            const bool distant=(lookout || islandView) && quality>=6.f && quality<11.f;
            if(distant)RealtimeView::SetUserMaxLOD(11.f);
            m_3dManager->Render(0.0);
            if(distant)RealtimeView::SetUserMaxLOD(quality);
			m_3dManager->GetLego3DView()->GetDevice()->Update();
		}

		cursor.Prev();

		while (cursor.Next(presenter)) {
			put(presenter);
		}

        // Publish only after the complete room has rendered, including its
        // negative-Z presenters. Never preserve switches across scenes.
        RoomControls::live()=controls.anchors;
        // The steering and body rigs project their controls later, in Flip.
        // Defer the read-only query until those hit areas are current.
        if (m_render3d && !m_mode2d && !fixedFrame && !lookout && !m_fullScreenMovie &&
            SDL_GetBooleanProperty(gameProps,"pad.aim",false) &&
            !SDL_GetBooleanProperty(gameProps,"room.transition",false) &&
            !SDL_GetBooleanProperty(gameProps,"view.directed",false) &&
            SDL_GetFloatProperty(gameProps,"rebrick.time",-1.f)<0.f &&
            SDL_GetFloatProperty(gameProps,"brand.time",-1.f)<0.f) {
            RoomControls::aimProbe()=[](int x, int y) {
                return InputManager() && InputManager()->CanClickAt(x,y);
            };
        }
		if (m_drawCursor) {
			DrawCursor();
		}

		if (m_drawFPS) {
			DrawFPS();
		}
	}
	else if (m_fullScreenMovie && (SDL_GetNumberProperty(SDL_GetGlobalProperties(),"rebrick.start",0)>0 ||
		SDL_GetNumberProperty(SDL_GetGlobalProperties(),"brand.start",0)>0)) {
		auto props=SDL_GetGlobalProperties();
		// Share the presenter's clock, including pauses. The game clock
		// covers the first tick before the movie presenter is attached.
		const bool brand=SDL_GetNumberProperty(props,"brand.start",0)>0;
		auto ms=Timer()->GetTime()+1-SDL_GetNumberProperty(props,brand?"brand.start":"rebrick.start",0);
		MxPresenterListCursor movies(m_presenters);
		if (movies.Last(presenter) && presenter->IsA("MxSmkPresenter") && presenter->GetAction()) {
			auto elapsed=presenter->GetAction()->GetElapsedTime();
			if (elapsed>=0 && SDL_abs((int)(elapsed-ms)) < 1500) ms=elapsed;
		}
		SDL_SetFloatProperty(props,brand?"brand.time":"rebrick.time",SDL_max(0.f,float(ms)*.001f));
		SDL_SetBooleanProperty(props,"isle.fixed",false);
		m_3dManager->GetLego3DView()->GetView()->Clear();
		if(!brand)m_3dManager->Render(0.0);
		m_3dManager->GetLego3DView()->GetDevice()->Update();
	}
	else if (m_fullScreenMovie) {
		MxPresenterListCursor cursor(m_presenters);

		if (cursor.Last(presenter)) {
			presenter->PutData();
		}
	}

	if (!m_paused) {
		if (m_render3d && m_videoParam.Flags().GetFlipSurfaces()) {
			m_3dManager->GetLego3DView()
				->GetView()
				->ForceUpdate(0, 0, m_videoParam.GetRect().GetWidth(), m_videoParam.GetRect().GetHeight());
		}

		UpdateRegion();
	}

	m_region->Reset();
	return SUCCESS;
}

inline void LegoVideoManager::DrawCursor()
{
	if (m_cursorX != m_cursorXCopy || m_cursorY != m_cursorYCopy) {
		if (m_cursorX >= 0 && m_cursorY >= 0) {
			m_cursorXCopy = m_cursorX;
			m_cursorYCopy = m_cursorY;
		}
	}

	LPDIRECTDRAWSURFACE ddSurface2 = m_displaySurface->GetDirectDrawSurface2();

	if (!m_cursorSurface) {
		return;
	}

	ddSurface2
		->BltFast(m_cursorXCopy, m_cursorYCopy, m_cursorSurface, &m_cursorRect, DDBLTFAST_WAIT | DDBLTFAST_SRCCOLORKEY);
}

// FUNCTION: LEGO1 0x1007bbc0
void LegoVideoManager::DrawFPS()
{
	if (m_fpsSurface == NULL) {
		int width = 64; // Big enough for 9999.99
		int height = 16;

		m_fpsSurface = m_displaySurface->CreateOffscreenSurface(width, height);
		SetRect(&m_fpsRect, 0, 0, width, height);

		if (m_fpsSurface == NULL) {
			return;
		}

		DDCOLORKEY colorKey;
		memset(&colorKey, 0, sizeof(colorKey));
		m_fpsSurface->SetColorKey(DDCKEY_SRCBLT, &colorKey);

		DDSURFACEDESC surfaceDesc;
		memset(&surfaceDesc, 0, sizeof(surfaceDesc));
		surfaceDesc.dwSize = sizeof(surfaceDesc);

		if (m_fpsSurface->Lock(NULL, &surfaceDesc, DDLOCK_WAIT, NULL) != DD_OK) {
			m_fpsSurface->Release();
			m_fpsSurface = NULL;
		}
		else {
			char* ptr = (char*) surfaceDesc.lpSurface;

			for (DWORD i = 0; i < surfaceDesc.dwHeight; i++) {
				memset(ptr, 0, surfaceDesc.lPitch);
				ptr += surfaceDesc.lPitch;
			}

			m_fpsSurface->Unlock(surfaceDesc.lpSurface);
			m_fpsLastTime = Timer()->GetTime();
			m_fpsFrameCount = 1.f;
		}
	}
	else {
		if (Timer()->GetTime() > m_fpsLastTime + 5000.f) {
			char buffer[32];
			MxFloat time = (Timer()->GetTime() - m_fpsLastTime) / 1000.0f;
			sprintf(buffer, "%.02f", m_fpsFrameCount / time);
			m_fpsLastTime = Timer()->GetTime();

			DDSURFACEDESC surfaceDesc;
			memset(&surfaceDesc, 0, sizeof(surfaceDesc));
			surfaceDesc.dwSize = sizeof(surfaceDesc);

			if (m_fpsSurface->Lock(NULL, &surfaceDesc, DDLOCK_WAIT, NULL) == DD_OK) {
				memset(surfaceDesc.lpSurface, 0, surfaceDesc.lPitch * surfaceDesc.dwHeight);

				// Bitmap font for FPS display.  The surface uses the display
				// pixel format, so each set pixel is written as bytesPerPixel
				// bytes of 0xFF (white in any RGB format).
				uint8_t* dst = (uint8_t*) surfaceDesc.lpSurface;
				int pitch = surfaceDesc.lPitch;
				int bytesPerPixel = surfaceDesc.ddpfPixelFormat.dwRGBBitCount / 8;
				if (bytesPerPixel < 1) {
					bytesPerPixel = 1;
				}
				const char* p = buffer;
				int px = 0;
				static const uint8_t g_digitFont[5][10] = {
					{0b1111, 0b0001, 0b1111, 0b1111, 0b1001, 0b1111, 0b1111, 0b1111, 0b1111, 0b1111},
					{0b1001, 0b0001, 0b0001, 0b0001, 0b1001, 0b1000, 0b1000, 0b0001, 0b1001, 0b1001},
					{0b1001, 0b0001, 0b1111, 0b1111, 0b1111, 0b1111, 0b1111, 0b0010, 0b1111, 0b1111},
					{0b1001, 0b0001, 0b1000, 0b0001, 0b0001, 0b0001, 0b1001, 0b0010, 0b1001, 0b0001},
					{0b1111, 0b0001, 0b1111, 0b1111, 0b0001, 0b1111, 0b1111, 0b0100, 0b1111, 0b1111},
				};
				while (*p) {
					if (*p >= '0' && *p <= '9') {
						int d = *p - '0';
						for (int row = 0; row < 5; ++row) {
							uint8_t bits = g_digitFont[row][d];
							for (int col = 0; col < 5; ++col) {
								if (bits & (1 << (4 - col))) {
									for (int dy = 0; dy < 2; ++dy) {
										for (int dx = 0; dx < 2; ++dx) {
											memset(
												dst + (row * 2 + dy) * pitch + (px + col * 2 + dx) * bytesPerPixel,
												0xff,
												bytesPerPixel
											);
										}
									}
								}
							}
						}
						px += 10;
					}
					else if (*p == '.') {
						for (int dy = 0; dy < 2; ++dy) {
							for (int dx = 0; dx < 2; ++dx) {
								memset(dst + (10 + dy) * pitch + (px + 2 + dx) * bytesPerPixel, 0xff, bytesPerPixel);
							}
						}
						px += 4;
					}
					++p;
				}

				m_fpsSurface->Unlock(surfaceDesc.lpSurface);
				m_fpsFrameCount = 1.f;
			}
		}
		else {
			m_fpsFrameCount += 1.f;
		}

		if (m_fpsSurface != NULL) {
			m_displaySurface->GetDirectDrawSurface2()
				->BltFast(20, 20, m_fpsSurface, &m_fpsRect, DDBLTFAST_WAIT | DDBLTFAST_SRCCOLORKEY);
			m_3dManager->GetLego3DView()->GetView()->ForceUpdate(20, 20, m_fpsRect.right, m_fpsRect.bottom);
		}
	}
}

// FUNCTION: LEGO1 0x1007c080
// FUNCTION: BETA10 0x100d6d28
MxPresenter* LegoVideoManager::GetPresenterAt(MxS32 p_x, MxS32 p_y)
{
	MxPresenterListCursor cursor(m_presenters);
	MxPresenter* presenter;

    const auto& bike=RoomControls::bicycle();
    const auto& road=RoomControls::road();
    const auto& grip=RoomControls::skating();
    const bool inHand=grip.contains(float(p_x),float(p_y));
	while (cursor.Prev(presenter)) {
        // Route the actual molded hand to the original button. The old
        // bitmap masks must not catch clicks through empty background.
        if(road.active && presenter->GetAction() && g_isleScript &&
           presenter->GetAction()->GetAtomId()==*g_isleScript){
            const int id=presenter->GetAction()->GetObjectId();
            if(auto* binding=RoadControls::sprite(id)){
                if(binding->hit(road,id,float(p_x),float(p_y),presenter->IsEnabled()))return presenter;
                continue;
            }
        }
        if(bike.active && presenter->GetAction() && g_isleScript &&
           presenter->GetAction()->GetAtomId()==*g_isleScript){
            const auto id=presenter->GetAction()->GetObjectId();
            // Meters are readouts only. Never block a world click or a
            // foreground switch with a retired dashboard or gauge bitmap.
            if(id==IsleScript::c_BikeDashboard_Bitmap || id==IsleScript::c_MotoBikeDashboard_Bitmap ||
               id==IsleScript::c_MotoBikeSpeedMeter || id==IsleScript::c_MotoBikeFuelMeter)continue;
            const bool moto=id>=IsleScript::c_MotoBikeArms_Mask_Bitmap && id<=IsleScript::c_MotoBikeInfoDown_Bitmap;
            if(moto || (id>=IsleScript::c_BikeArms_Mask_Bitmap && id<=IsleScript::c_BikeInfoDown_Bitmap)){
                if(moto!=bike.motorcycle)continue;
                const float x=float(p_x),y=float(p_y);
                // The idle Style:Map child is deliberately disabled. It
                // carries the dismount action, not a visible bitmap.
                if(id==IsleScript::c_BikeArms_Mask_Bitmap || id==IsleScript::c_MotoBikeArms_Mask_Bitmap){
                    if(bike.onHands(x,y))return presenter;
                    continue;
                }
                const bool hit=(moto || id>=IsleScript::c_BikeInfoUp_Bitmap) ? bike.info.contains(x,y) :
                    bike.bell.contains(x,y)||bike.lever.contains(x,y);
                if(hit && presenter->IsEnabled())return presenter;
                continue;
            }
        }
        if(grip.palm.rx>0.f && presenter->GetAction() && g_isleScript &&
           presenter->GetAction()->GetAtomId()==*g_isleScript){
            auto id=presenter->GetAction()->GetObjectId();
            if(id==IsleScript::c_SkatePizza_Bitmap)continue;
            if(id==IsleScript::c_SkateArms_Mask_Bitmap_236 || id==IsleScript::c_SkateArms_Mask_Bitmap_237){
                if(inHand && presenter->IsEnabled())return presenter;
                continue;
            }
        }
		if (presenter->IsHit(p_x, p_y)) {
			return presenter;
		}
	}

	return NULL;
}

// FUNCTION: LEGO1 0x1007c180
// FUNCTION: BETA10 0x100d6df4
MxPresenter* LegoVideoManager::GetPresenterByActionObjectName(const char* p_actionObjectName)
{
	MxPresenterListCursor cursor(m_presenters);
	MxPresenter* presenter;

	while (TRUE) {
		if (!cursor.Prev(presenter)) {
			return NULL;
		}

		if (!presenter->GetAction()) {
			continue;
		}

		if (SDL_strcasecmp(presenter->GetAction()->GetObjectName(), p_actionObjectName) == 0) {
			return presenter;
		}
	}
}

// FUNCTION: LEGO1 0x1007c290
// FUNCTION: BETA10 0x100d731e
MxResult LegoVideoManager::RealizePalette(MxPalette* p_pallete)
{
	if (p_pallete && m_videoParam.GetPalette()) {
		p_pallete->GetEntries(m_paletteEntries);
		m_videoParam.GetPalette()->SetEntries(m_paletteEntries);
		m_displaySurface->SetPalette(m_videoParam.GetPalette());
	}

	return SUCCESS;
}

// FUNCTION: LEGO1 0x1007c2d0
MxResult LegoVideoManager::ResetPalette(MxBool p_ignoreSkyColor)
{
	MxResult result = FAILURE;

	if (m_videoParam.GetPalette() != NULL) {
		m_videoParam.GetPalette()->Reset(p_ignoreSkyColor);
		m_displaySurface->SetPalette(m_videoParam.GetPalette());
		result = SUCCESS;
	}

	return result;
}

// FUNCTION: LEGO1 0x1007c300
void LegoVideoManager::EnableFullScreenMovie(MxBool p_enable)
{
	EnableFullScreenMovie(p_enable, TRUE);
}

// FUNCTION: LEGO1 0x1007c310
void LegoVideoManager::EnableFullScreenMovie(MxBool p_enable, MxBool p_scale)
{
	if (!p_enable) {
		SDL_SetNumberProperty(SDL_GetGlobalProperties(),"brand.start",0);
		SDL_SetFloatProperty(SDL_GetGlobalProperties(),"brand.time",-1.f);
		SDL_SetNumberProperty(SDL_GetGlobalProperties(), "rebrick.start", 0);
		SDL_SetFloatProperty(SDL_GetGlobalProperties(), "rebrick.time", -1.f);
	}
	if (m_isFullscreenMovie != p_enable) {
		m_isFullscreenMovie = p_enable;

		if (p_enable) {
			assert(!m_savedPalette);
			m_savedPalette = m_videoParam.GetPalette()->Clone();
			OverrideSkyColor(FALSE);

			m_displaySurface->GetVideoParam().Flags().SetDoubleScaling(p_scale);

			m_render3d = FALSE;
			m_fullScreenMovie = TRUE;
		}
		else {
			m_displaySurface->ClearScreen();
			m_displaySurface->GetVideoParam().Flags().SetDoubleScaling(FALSE);

			// restore previous pallete
			assert(m_savedPalette);
			RealizePalette(m_savedPalette);
			delete m_savedPalette;
			m_savedPalette = NULL;

			// update region where video used to be
			MxRect32 rect(
				0,
				0,
				m_videoParam.GetRect().GetRight() - m_videoParam.GetRect().GetLeft(),
				m_videoParam.GetRect().GetBottom() - m_videoParam.GetRect().GetTop()
			);

			InvalidateRect(rect);
			UpdateRegion();
			OverrideSkyColor(TRUE);

			m_render3d = TRUE;
			m_fullScreenMovie = FALSE;
		}
	}

	if (p_enable) {
		m_displaySurface->GetVideoParam().Flags().SetDoubleScaling(p_scale);
	}
	else {
		m_displaySurface->GetVideoParam().Flags().SetDoubleScaling(FALSE);
	}
}

// FUNCTION: LEGO1 0x1007c440
void LegoVideoManager::SetSkyColor(float p_red, float p_green, float p_blue)
{
	PALETTEENTRY colorStructure;

	colorStructure.peRed = (p_red * 255.0f);
	colorStructure.peGreen = (p_green * 255.0f);
	colorStructure.peBlue = (p_blue * 255.0f);
	colorStructure.peFlags = D3DPAL_RESERVED | PC_NOCOLLAPSE;
	m_videoParam.GetPalette()->SetSkyColor(&colorStructure);
	m_videoParam.GetPalette()->SetOverrideSkyColor(TRUE);
	m_3dManager->GetLego3DView()->GetView()->SetBackgroundColor(p_red, p_green, p_blue);
}

// FUNCTION: LEGO1 0x1007c4c0
void LegoVideoManager::OverrideSkyColor(MxBool p_shouldOverride)
{
	m_videoParam.GetPalette()->SetOverrideSkyColor(p_shouldOverride);
}

// FUNCTION: LEGO1 0x1007c4d0
// FUNCTION: BETA10 0x100d77d3
void LegoVideoManager::UpdateView(MxU32 p_x, MxU32 p_y, MxU32 p_width, MxU32 p_height)
{
	if (p_width == 0) {
		p_width = m_videoParam.GetRect().GetWidth();
	}
	if (p_height == 0) {
		p_height = m_videoParam.GetRect().GetHeight();
	}

	if (!m_paused) {
		m_3dManager->GetLego3DView()->GetView()->ForceUpdate(p_x, p_y, p_width, p_height);
	}
}

// FUNCTION: LEGO1 0x1007c520
void LegoVideoManager::Enter2DMode()
{
	m_mode2d = TRUE;
	m_render3d = FALSE;
	m_videoParam.GetPalette()->SetOverrideSkyColor(FALSE);

	m_displaySurface->ClearScreen();
	InputManager()->EnableInputProcessing();
	InputManager()->SetButtonDownAsSpace(TRUE);
}

extern void ViewportDestroyCallback(IDirect3DRMObject*, void*);

// FUNCTION: LEGO1 0x1007c560
int LegoVideoManager::EnableRMDevice()
{
	IDirect3DRMViewport* viewport;

	if (!m_paused) {
		return -1;
	}

	TglImpl::DeviceImpl* deviceImpl = (TglImpl::DeviceImpl*) m_3dManager->GetLego3DView()->GetDevice();
	IDirect3DRMDevice2* d3drmDev2 = NULL;
	IDirect3D2* d3d2 = m_direct3d->Direct3D();
	IDirect3DDevice2* d3dDev2 = m_direct3d->Direct3DDevice();

	int result = -1;
	IDirect3DRM2* d3drm2 = ((TglImpl::RendererImpl*) m_renderer)->ImplementationData();

	m_direct3d->RestoreSurfaces();

	if (d3drm2->CreateDeviceFromD3D(d3d2, d3dDev2, &d3drmDev2) == D3DRM_OK) {
		viewport = NULL;
		deviceImpl->SetImplementationData(d3drmDev2);

		if (d3drm2->CreateViewport(d3drmDev2, m_camera, 0, 0, m_cameraWidth, m_cameraHeight, &viewport) == D3DRM_OK) {
			viewport->SetBack(m_back);
			viewport->SetFront(m_front);
			viewport->SetField(m_fov);
			viewport->SetCamera(m_camera);
			viewport->SetProjection(m_projection);
			viewport->SetAppData((LPD3DRM_APPDATA) m_appdata);
			d3drmDev2->SetQuality(m_quality);
			d3drmDev2->SetShades(m_shades);
			d3drmDev2->SetTextureQuality(m_textureQuality);
			d3drmDev2->SetRenderMode(m_rendermode);
			d3drmDev2->SetDither(m_dither);
			d3drmDev2->SetBufferCount(m_bufferCount);
			m_camera->Release();
			m_camera = nullptr;

			if (viewport->AddDestroyCallback(ViewportDestroyCallback, m_appdata) == D3DRM_OK) {
				((TglImpl::ViewImpl*) m_3dManager->GetLego3DView()->GetView())->SetImplementationData(viewport);
				m_paused = 0;
				result = 0;
			}
		}
	}

	return result;
}

// FUNCTION: LEGO1 0x1007c740
int LegoVideoManager::DisableRMDevice()
{
	if (m_paused) {
		return -1;
	}

	IDirect3DRMDevice2* d3drmDev2 =
		((TglImpl::DeviceImpl*) m_3dManager->GetLego3DView()->GetDevice())->ImplementationData();

	if (d3drmDev2 != NULL) {
		IDirect3DRMViewportArray* viewportArray = NULL;

		if (d3drmDev2->GetViewports(&viewportArray) == D3DRM_OK && viewportArray != NULL) {
			if (viewportArray->GetSize() == 1) {
				IDirect3DRMViewport* viewport = NULL;

				if (viewportArray->GetElement(0, &viewport) == D3DRM_OK) {
					m_back = viewport->GetBack();
					m_front = viewport->GetFront();
					m_cameraWidth = viewport->GetWidth();
					m_cameraHeight = viewport->GetHeight();
					m_fov = viewport->GetField();
					viewport->GetCamera(&m_camera);
					m_projection = viewport->GetProjection();
					m_appdata = (ViewportAppData*) viewport->GetAppData();
					viewportArray->Release();
					viewport->Release();
					viewport->DeleteDestroyCallback(ViewportDestroyCallback, this->m_appdata);
					viewport->Release();
					m_paused = 1;
					m_direct3d->Direct3D()->AddRef();
					m_direct3d->Direct3DDevice()->AddRef();
				}
				else {
					viewportArray->Release();
				}
			}
		}

		m_quality = d3drmDev2->GetQuality();
		m_shades = d3drmDev2->GetShades();
		m_textureQuality = d3drmDev2->GetTextureQuality();
		m_rendermode = d3drmDev2->GetRenderMode();
		m_dither = d3drmDev2->GetDither();
		m_bufferCount = d3drmDev2->GetBufferCount();
		d3drmDev2->Release();
	}

	if (m_paused) {
		return 0;
	}
	else {
		return -1;
	}
}

// FUNCTION: LEGO1 0x1007c930
MxResult LegoVideoManager::ConfigureD3DRM()
{
	IDirect3DRMDevice2* d3drm =
		((TglImpl::DeviceImpl*) m_3dManager->GetLego3DView()->GetDevice())->ImplementationData();

	if (!d3drm) {
		return FAILURE;
	}

	MxAssignedDevice* assignedDevice = m_direct3d->AssignedDevice();

	if (assignedDevice && assignedDevice->GetFlags() & MxAssignedDevice::c_hardwareMode) {
		if ((assignedDevice->GetDesc().dpcTriCaps.dwTextureFilterCaps & D3DPTFILTERCAPS_LINEAR) ==
			D3DPTFILTERCAPS_LINEAR) {
			d3drm->SetTextureQuality(D3DRMTEXTURE_LINEAR);
		}

		d3drm->SetDither(TRUE);

		if ((assignedDevice->GetDesc().dpcTriCaps.dwShadeCaps & D3DPSHADECAPS_ALPHAFLATBLEND) ==
			D3DPSHADECAPS_ALPHAFLATBLEND) {
			d3drm->SetRenderMode(D3DRMRENDERMODE_BLENDEDTRANSPARENCY);
		}
	}

	return SUCCESS;
}

void LegoVideoManager::SetCursorBitmap(const CursorBitmap* p_cursorBitmap)
{
	if (p_cursorBitmap == NULL) {
		m_drawCursor = FALSE;
		return;
	}

	if (m_cursorSurface != NULL) {
		m_cursorSurface->Release();
		m_cursorSurface = NULL;
	}

	m_cursorRect.top = 0;
	m_cursorRect.left = 0;
	m_cursorRect.bottom = p_cursorBitmap->height;
	m_cursorRect.right = p_cursorBitmap->width;

	m_cursorSurface = MxDisplaySurface::CreateCursorSurface(p_cursorBitmap, m_videoParam.GetPalette());

	if (m_cursorSurface == NULL) {
		m_drawCursor = FALSE;
		return;
	}

	m_drawCursor = TRUE;
}
