    # Single moulded cross with a bored hub. Each blade is a closed thin shell,
    # split lengthwise along a low rib. The pin remains below the central hole.
    color='087b3a'
    hub=p+Y*.052*S
    spindle(color,hub,I,[(.078*S,.081*S),(.003*S,.081*S),(.003*S,.274*S),(.078*S,.274*S),(.078*S,.081*S)],24)
    cylinder(pine,p-Y*.22*S,p+Y*.058*S,.164*S,.226*S,12)
    for j in range(4):
        d=rot(j*pi*.5+.23)[0];side=np.cross(d,Y)
        def point(u,v,level):
            h=.047+.35*sin((u-.12)*pi/2.27)-.181*u-abs(v)*.163
            return hub+S*(d*u+side*v+Y*(h+.058*level))
        # Alternating, swept notches. Both the upper and lower faces and all
        # cutout edges are built explicitly so they also cast shaped shadows.
        outline=[(.169,.131),(.296,.227),(.433,.314),(.52,.32),(.53,.283),(.438,.143),
                 (.731,.373),(.776,.362),(.77,.321),(.616,.122),(.998,.407),(1.037,.394),
                 (1.023,.339),(.841,.121),(1.27,.399),(1.296,.362),(1.268,.322),(1.086,.105),
                 (1.519,.354),(1.568,.328),(1.539,.269),(1.346,.092),(1.797,.301),(1.838,.27),
                 (1.793,.208),(1.611,.069),(2.045,.206),(2.082,.181),(2.037,.124),(1.915,.069),
                 (2.246,.054),(2.309,.0)]
        for sign in [-1,1]:
            for i in range(len(outline)-1):
                u,v=outline[i];a,b=outline[i+1]
                # Inner connections stop at the base of the next cutout.
                def root(t,x):
                    return t-max(0,x-.075)*.99
                q0=root(u,v);q1=root(a,b)
                # Solid triangle fan per tooth, with a continuous central spine.
                if i in [0,4,5,8,9,12,13,16,17,20,21,24,25,28,29]:pass
                h0=point(u,v*sign,1);h1=point(a,b*sign,1)
                l0=point(u,v*sign,0);l1=point(a,b*sign,0)
                panel(color,h0,h1,l1,l0,both=True)
        knots=[0,5,9,13,17,21,25,29,31]
        for k,(ia,ib) in enumerate(zip(knots,knots[1:])):
            u0,v0=outline[ia];u1,v1=outline[ib]
            for sign in [-1,1]:
                for lev in [0,1]:
                    chain=[point(u,v*sign,lev) for u,v in outline[ia:ib+1]]
                    start=point(u0,0,lev);end=point(u1,0,lev)
                    faces=[]
                    for a,b in zip(chain,chain[1:]):faces.append([chain[0],a,b])
                    faces.extend([[start,chain[0],chain[-1]],[start,chain[-1],end]])
                    data=V(faces)
                    # Orient faceted plastic consistently, top and bottom.
                    ids=np.cross(data[:,1]-data[:,0],data[:,2]-data[:,0])[:,1]*(lev-.5)<0
                    data[ids]=data[ids,::-1]
                    emit(color,data)
        bar(color,point(.136,0,1),point(.424,0,1),.072*S,.066*S)

