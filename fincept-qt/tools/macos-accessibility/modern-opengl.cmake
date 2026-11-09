# Match Fincept's existing workaround for SDKs where Apple removed AGL.
if(APPLE AND NOT TARGET WrapOpenGL::WrapOpenGL)
    find_package(OpenGL REQUIRED)
    add_library(WrapOpenGL::WrapOpenGL INTERFACE IMPORTED GLOBAL)
    target_link_libraries(WrapOpenGL::WrapOpenGL INTERFACE "-framework OpenGL")
    set(WrapOpenGL_FOUND ON)
endif()
