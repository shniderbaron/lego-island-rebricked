// Outdoor point lamps. XYZ in world space, W is relative power.
// Four fixtures per cluster. Include the full radius sqrt(45) of
// each pool when updating its sphere. No limit by camera distance.
static const int townClusterCount=18;
static const float4 townLamp[4*townClusterCount]={
    // Cluster 0
    float4(-35.156f,2.391f,-40.469f,1.f),
    float4(-33.610f,2.390f,-47.600f,1.f),
    float4(-32.f,2.14f,-45.2f,1.4f),
    float4(-30.46875f,2.390f,-50.3125f,1.f),
    // Cluster 1
    float4(-28.500f,2.390f,-42.560f,1.f),
    float4(-25.46875f,4.3125f,-47.9375f,1.70f),
    float4(-23.15f,2.5f,-43.35f,1.26f),
    float4(-20.5f,2.34f,-43.61f,1.65f),
    // Cluster 2
    float4(-17.8f,2.5f,-43.6f,1.32f),
    float4(-17.400f,2.323f,-51.170f,1.f),
    float4(-16.990f,2.390f,-42.500f,1.f),
    float4(-12.4f,3.3f,-45.81f,1.26f),
    // Cluster 3
    float4(-9.100f,2.390f,-42.230f,1.f),
    float4(-5.530f,2.131f,-51.550f,1.f),
    float4(-4.5f,3.21f,-48.02f,1.32f),
    float4(-2.600f,2.390f,-42.650f,1.f),
    // Cluster 4
    float4(5.46875f,2.390f,-42.34375f,1.f),
    float4(6.47f,4.2f,-41.69f,1.6f),
    float4(10.220f,1.813f,-51.380f,1.f),
    float4(12.550f,2.390f,-42.240f,1.f),
    // Cluster 5
    float4(-73.90625f,12.3125f,-7.f,1.70f),
    float4(-60.5f,9.f,-40.f,1.25f),
    float4(-58.28125f,18.3125f,20.5f,1.70f),
    float4(-19.9f,2.3f,-40.4f,1.7f),
    // Cluster 6
    float4(-11.100f,2.390f,-38.040f,1.f),
    float4(-6.406f,2.390f,-29.219f,1.f),
    float4(-1.780f,2.390f,-34.220f,1.f),
    float4(-1.770f,2.390f,-24.550f,1.f),
    // Cluster 7
    float4(11.6f,1.93f,-15.f,1.65f),
    float4(0.050f,2.390f,-1.280f,1.f),
    float4(-14.220f,2.390f,-0.610f,1.f),
    float4(-6.260f,2.390f,-0.530f,1.f),
    // Cluster 8
    float4(-31.5f,3.9f,4.3f,1.6f),
    float4(-23.5f,3.74f,4.5f,1.53f),
    float4(-21.100f,2.390f,11.450f,1.f),
    float4(-15.f,2.2f,10.3f,1.43f),
    // Cluster 9
    float4(-10.400f,3.390f,25.500f,1.f),
    float4(-4.f,3.76f,9.4f,1.51f),
    float4(4.410f,3.241f,26.270f,1.f),
    float4(14.219f,2.390f,1.094f,1.f),
    // Cluster 10
    float4(19.460f,1.623f,-52.180f,1.f),
    float4(66.500f,3.627f,-48.000f,1.f),
    float4(20.300f,2.390f,-42.240f,1.f),
    float4(30.040f,2.390f,-40.800f,1.f),
    // Cluster 11
    float4(33.906f,2.390f,-37.656f,1.f),
    float4(21.670f,2.390f,-34.480f,1.f),
    float4(30.240f,2.390f,-26.360f,1.f),
    float4(18.740f,2.390f,-19.540f,1.f),
    // Cluster 12
    float4(66.540f,3.390f,-85.120f,1.f),
    float4(73.960f,2.390f,-21.200f,1.f),
    float4(91.6f,12.76f,-13.25f,1.6f),
    float4(99.844f,2.390f,-49.531f,1.f),
    // Cluster 13
    float4(19.400f,2.390f,-12.670f,1.f),
    float4(21.730f,2.390f,-8.700f,1.f),
    float4(32.900f,2.390f,-3.830f,1.f),
    float4(33.000f,2.390f,-1.980f,1.f),
    // Cluster 14
    float4(26.f,2.35f,.6f,1.51f),
    float4(30.550f,2.390f,3.720f,1.f),
    float4(21.570f,2.390f,11.800f,1.f),
    float4(30.310f,3.925f,21.640f,1.f),
    // Cluster 15
    float4(16.300f,3.731f,26.120f,1.f),
    float4(38.400f,5.193f,26.230f,1.f),
    float4(46.71875f,5.9226f,34.21875f,1.f),
    float4(61.71875f,6.390f,34.53125f,1.f),
    // Cluster 16
    float4(70.190f,2.878f,-9.450f,1.f),
    float4(88.960f,11.390f,-6.000f,1.f),
    float4(87.34375f,12.92184f,-.4375f,1.70f),
    float4(91.240f,6.390f,18.580f,1.f),
    // Cluster 17
    float4(92.1f,6.8f,21.17f,1.65f),
    float4(77.344f,6.390f,25.781f,1.f),
    float4(91.150f,6.390f,32.220f,1.f),
    float4(77.34375f,6.390f,34.53125f,1.f),
};

// XYZ is the center, W is the squared radius (rounded outwards).
static const float4 townSphere[townClusterCount]={
    float4(-32.81238,2.26550,-45.39075,148.175),
    float4(-24.50000,3.32625,-45.24875,135.252),
    float4(-15.10000,2.81150,-46.83500,135.761),
    float4(-5.85000,2.67050,-46.89000,153.966),
    float4(9.00938,3.00650,-46.53500,151.548),
    float4(-46.90312,10.30625,-9.95000,2322.158),
    float4(-6.43500,2.39000,-31.29500,222.638),
    float4(-1.31000,2.16000,-7.76500,463.149),
    float4(-23.25000,3.05000,7.87500,248.106),
    float4(1.90950,3.07500,13.68200,592.417),
    float4(42.98000,2.62500,-46.49000,957.236),
    float4(26.32300,2.39000,-28.59800,343.476),
    float4(83.19200,7.57500,-49.18500,2166.551),
    float4(26.20000,2.39000,-7.32500,236.213),
    float4(26.06000,3.13750,11.12000,327.370),
    float4(39.00938,5.06050,30.32562,890.663),
    float4(80.71500,7.89992,4.56500,622.616),
    float4(84.72188,6.59500,27.85062,277.742),
};
