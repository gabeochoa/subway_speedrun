#pragma once
// The OpenGL 3 calls this game makes, through the loader raylib already carries.
#define APIENTRY
typedef unsigned int GLenum; typedef unsigned char GLboolean; typedef unsigned int GLbitfield;
typedef signed char GLbyte; typedef short GLshort; typedef int GLint; typedef int GLsizei;
typedef unsigned char GLubyte; typedef unsigned short GLushort; typedef unsigned int GLuint;
typedef float GLfloat; typedef float GLclampf; typedef double GLdouble; typedef double GLclampd; typedef void GLvoid;
typedef char GLchar;
typedef int64_t GLint64;
typedef uint64_t GLuint64;
typedef int64_t GLintptr;
typedef int64_t GLsizeiptr;
#ifndef GL_ARRAY_BUFFER
#define GL_ARRAY_BUFFER 0x8892
#endif
#ifndef GL_BLEND
#define GL_BLEND 0x0BE2
#endif
#ifndef GL_BYTE
#define GL_BYTE 0x1400
#endif
#ifndef GL_CLAMP_TO_EDGE
#define GL_CLAMP_TO_EDGE 0x812F
#endif
#ifndef GL_COLOR_ATTACHMENT0
#define GL_COLOR_ATTACHMENT0 0x8CE0
#endif
#ifndef GL_COLOR_BUFFER_BIT
#define GL_COLOR_BUFFER_BIT 0x00004000
#endif
#ifndef GL_COMPRESSED_RED_RGTC1
#define GL_COMPRESSED_RED_RGTC1 0x8DBB
#endif
#ifndef GL_COMPRESSED_RG_RGTC2
#define GL_COMPRESSED_RG_RGTC2 0x8DBD
#endif
#ifndef GL_CULL_FACE
#define GL_CULL_FACE 0x0B44
#endif
#ifndef GL_DEPTH_ATTACHMENT
#define GL_DEPTH_ATTACHMENT 0x8D00
#endif
#ifndef GL_DEPTH_BUFFER_BIT
#define GL_DEPTH_BUFFER_BIT 0x00000100
#endif
#ifndef GL_DEPTH_COMPONENT
#define GL_DEPTH_COMPONENT 0x1902
#endif
#ifndef GL_DEPTH_COMPONENT32F
#define GL_DEPTH_COMPONENT32F 0x8CAC
#endif
#ifndef GL_DEPTH_TEST
#define GL_DEPTH_TEST 0x0B71
#endif
#ifndef GL_SCISSOR_TEST
#define GL_SCISSOR_TEST 0x0C11
#endif
#ifndef GL_DRAW_FRAMEBUFFER
#define GL_DRAW_FRAMEBUFFER 0x8CA9
#endif
#ifndef GL_DRAW_FRAMEBUFFER_BINDING
#define GL_DRAW_FRAMEBUFFER_BINDING GL_FRAMEBUFFER_BINDING
#endif
#ifndef GL_DYNAMIC_DRAW
#define GL_DYNAMIC_DRAW 0x88E8
#endif
#ifndef GL_ELEMENT_ARRAY_BUFFER
#define GL_ELEMENT_ARRAY_BUFFER 0x8893
#endif
#ifndef GL_FALSE
#define GL_FALSE 0
#endif
#ifndef GL_FLOAT
#define GL_FLOAT 0x1406
#endif
#ifndef GL_FRAMEBUFFER
#define GL_FRAMEBUFFER 0x8D40
#endif
#ifndef GL_FRAMEBUFFER_BINDING
#define GL_FRAMEBUFFER_BINDING 0x8CA6
#endif
#ifndef GL_FRAMEBUFFER_COMPLETE
#define GL_FRAMEBUFFER_COMPLETE 0x8CD5
#endif
#ifndef GL_LINEAR
#define GL_LINEAR 0x2601
#endif
#ifndef GL_LINEAR_MIPMAP_LINEAR
#define GL_LINEAR_MIPMAP_LINEAR 0x2703
#endif
#ifndef GL_MAP_INVALIDATE_BUFFER_BIT
#define GL_MAP_INVALIDATE_BUFFER_BIT 0x0008
#endif
#ifndef GL_MAP_UNSYNCHRONIZED_BIT
#define GL_MAP_UNSYNCHRONIZED_BIT 0x0020
#endif
#ifndef GL_MAP_WRITE_BIT
#define GL_MAP_WRITE_BIT 0x0002
#endif
#ifndef GL_NEAREST
#define GL_NEAREST 0x2600
#endif
#ifndef GL_NO_ERROR
#define GL_NO_ERROR 0
#endif
#ifndef GL_ONE
#define GL_ONE 1
#endif
#ifndef GL_ONE_MINUS_SRC_ALPHA
#define GL_ONE_MINUS_SRC_ALPHA 0x0303
#endif
#ifndef GL_POLYGON_OFFSET_FILL
#define GL_POLYGON_OFFSET_FILL 0x8037
#endif
#ifndef GL_R11F_G11F_B10F
#define GL_R11F_G11F_B10F 0x8C3A
#endif
#ifndef GL_READ_FRAMEBUFFER
#define GL_READ_FRAMEBUFFER 0x8CA8
#endif
#ifndef GL_READ_FRAMEBUFFER_BINDING
#define GL_READ_FRAMEBUFFER_BINDING 0x8CAA
#endif
#ifndef GL_RENDERBUFFER
#define GL_RENDERBUFFER 0x8D41
#endif
#ifndef GL_REPEAT
#define GL_REPEAT 0x2901
#endif
#ifndef GL_RG
#define GL_RG 0x8227
#endif
#ifndef GL_RG8
#define GL_RG8 0x822B
#endif
#ifndef GL_RGB
#define GL_RGB 0x1907
#endif
#ifndef GL_RGB9_E5
#define GL_RGB9_E5 0x8C3D
#endif
#ifndef GL_RGBA
#define GL_RGBA 0x1908
#endif
#ifndef GL_RGBA16F
#define GL_RGBA16F 0x881A
#endif
#ifndef GL_RGBA16UI
#define GL_RGBA16UI 0x8D76
#endif
#ifndef GL_RGBA8
#define GL_RGBA8 0x8058
#endif
#ifndef GL_RGBA_INTEGER
#define GL_RGBA_INTEGER 0x8D99
#endif
#ifndef GL_SAMPLE_ALPHA_TO_COVERAGE
#define GL_SAMPLE_ALPHA_TO_COVERAGE 0x809E
#endif
#ifndef GL_SRC_ALPHA
#define GL_SRC_ALPHA 0x0302
#endif
#ifndef GL_SRC_COLOR
#define GL_SRC_COLOR 0x0300
#endif
#ifndef GL_STATIC_DRAW
#define GL_STATIC_DRAW 0x88E4
#endif
#ifndef GL_STREAM_DRAW
#define GL_STREAM_DRAW 0x88E0
#endif
#ifndef GL_TEXTURE0
#define GL_TEXTURE0 0x84C0
#endif
#ifndef GL_TEXTURE_2D
#define GL_TEXTURE_2D 0x0DE1
#endif
#ifndef GL_TEXTURE_2D_ARRAY
#define GL_TEXTURE_2D_ARRAY 0x8C1A
#endif
#ifndef GL_TEXTURE_3D
#define GL_TEXTURE_3D 0x806F
#endif
#ifndef GL_TEXTURE_MAG_FILTER
#define GL_TEXTURE_MAG_FILTER 0x2800
#endif
#ifndef GL_TEXTURE_MAX_LEVEL
#define GL_TEXTURE_MAX_LEVEL 0x813D
#endif
#ifndef GL_TEXTURE_MIN_FILTER
#define GL_TEXTURE_MIN_FILTER 0x2801
#endif
#ifndef GL_TEXTURE_WRAP_R
#define GL_TEXTURE_WRAP_R 0x8072
#endif
#ifndef GL_TEXTURE_WRAP_S
#define GL_TEXTURE_WRAP_S 0x2802
#endif
#ifndef GL_TEXTURE_WRAP_T
#define GL_TEXTURE_WRAP_T 0x2803
#endif
#ifndef GL_TRIANGLES
#define GL_TRIANGLES 0x0004
#endif
#ifndef GL_TRIANGLE_STRIP
#define GL_TRIANGLE_STRIP 0x0005
#endif
#ifndef GL_TRUE
#define GL_TRUE 1
#endif
#ifndef GL_UNPACK_ALIGNMENT
#define GL_UNPACK_ALIGNMENT 0x0CF5
#endif
#ifndef GL_UNSIGNED_BYTE
#define GL_UNSIGNED_BYTE 0x1401
#endif
#ifndef GL_UNSIGNED_INT
#define GL_UNSIGNED_INT 0x1405
#endif
#ifndef GL_UNSIGNED_INT_5_9_9_9_REV
#define GL_UNSIGNED_INT_5_9_9_9_REV 0x8C3E
#endif
#ifndef GL_UNSIGNED_SHORT
#define GL_UNSIGNED_SHORT 0x1403
#endif
#ifndef GL_ZERO
#define GL_ZERO 0
#endif
#ifndef GL_TEXTURE_CUBE_MAP
#define GL_TEXTURE_CUBE_MAP 0x8513
#endif
#ifndef GL_TEXTURE_CUBE_MAP_POSITIVE_X
#define GL_TEXTURE_CUBE_MAP_POSITIVE_X 0x8515
#endif
#ifndef GL_TEXTURE_CUBE_MAP_SEAMLESS
#define GL_TEXTURE_CUBE_MAP_SEAMLESS 0x884F
#endif
#ifndef GL_SYNC_GPU_COMMANDS_COMPLETE
#define GL_SYNC_GPU_COMMANDS_COMPLETE 0x9117
#endif
#ifndef GL_SYNC_FLUSH_COMMANDS_BIT
#define GL_SYNC_FLUSH_COMMANDS_BIT 0x00000001
#endif
#ifndef GL_TIMEOUT_IGNORED
#define GL_TIMEOUT_IGNORED 0xFFFFFFFFFFFFFFFFull
#endif
typedef struct __GLsync *GLsync;
extern "C" void APIENTRY (*glad_glActiveTexture)(GLenum texture);
#define glActiveTexture glad_glActiveTexture
extern "C" void APIENTRY (*glad_glBindBuffer)(GLenum target, GLuint buffer);
#define glBindBuffer glad_glBindBuffer
extern "C" void APIENTRY (*glad_glBindFramebuffer)(GLenum target, GLuint framebuffer);
#define glBindFramebuffer glad_glBindFramebuffer
extern "C" void APIENTRY (*glad_glBindRenderbuffer)(GLenum target, GLuint renderbuffer);
#define glBindRenderbuffer glad_glBindRenderbuffer
extern "C" void APIENTRY (*glad_glBindTexture)(GLenum target, GLuint texture);
#define glBindTexture glad_glBindTexture
extern "C" void APIENTRY (*glad_glBindVertexArray)(GLuint array);
#define glBindVertexArray glad_glBindVertexArray
extern "C" void APIENTRY (*glad_glBlendFunc)(GLenum sfactor, GLenum dfactor);
#define glBlendFunc glad_glBlendFunc
extern "C" void APIENTRY (*glad_glBlendFuncSeparate)(GLenum sfactorRGB, GLenum dfactorRGB, GLenum sfactorAlpha, GLenum dfactorAlpha);
#define glBlendFuncSeparate glad_glBlendFuncSeparate
extern "C" void APIENTRY (*glad_glBlitFramebuffer)(GLint srcX0, GLint srcY0, GLint srcX1, GLint srcY1, GLint dstX0, GLint dstY0, GLint dstX1, GLint dstY1, GLbitfield mask, GLenum filter);
#define glBlitFramebuffer glad_glBlitFramebuffer
extern "C" void APIENTRY (*glad_glBufferData)(GLenum target, GLsizeiptr size, const GLvoid *data, GLenum usage);
#define glBufferData glad_glBufferData
extern "C" void APIENTRY (*glad_glBufferSubData)(GLenum, GLintptr, GLsizeiptr, const GLvoid *);
#define glBufferSubData glad_glBufferSubData
extern "C" GLenum APIENTRY (*glad_glCheckFramebufferStatus)(GLenum target);
#define glCheckFramebufferStatus glad_glCheckFramebufferStatus
extern "C" void APIENTRY (*glad_glClear)(GLbitfield mask);
#define glClear glad_glClear
extern "C" void APIENTRY (*glad_glClearColor)(GLfloat red, GLfloat green, GLfloat blue, GLfloat alpha);
#define glClearColor glad_glClearColor
extern "C" void APIENTRY (*glad_glCompressedTexImage2D)(GLenum target, GLint level, GLenum internalformat, GLsizei width, GLsizei height, GLint border, GLsizei imageSize, const GLvoid *data);
#define glCompressedTexImage2D glad_glCompressedTexImage2D
extern "C" void APIENTRY (*glad_glCompressedTexSubImage2D)(GLenum, GLint, GLint, GLint, GLsizei, GLsizei, GLenum, GLsizei, const GLvoid *);
#define glCompressedTexSubImage2D glad_glCompressedTexSubImage2D
extern "C" void APIENTRY (*glad_glCompressedTexImage3D)(GLenum target, GLint level, GLenum internalformat, GLsizei width, GLsizei height, GLsizei depth, GLint border, GLsizei imageSize, const GLvoid *data);
#define glCompressedTexImage3D glad_glCompressedTexImage3D
extern "C" void APIENTRY (*glad_glCompressedTexSubImage3D)(GLenum target, GLint level, GLint xoffset, GLint yoffset, GLint zoffset, GLsizei width, GLsizei height, GLsizei depth, GLenum format, GLsizei imageSize, const GLvoid *data);
#define glCompressedTexSubImage3D glad_glCompressedTexSubImage3D
extern "C" void APIENTRY (*glad_glDepthMask)(GLboolean flag);
#define glDepthMask glad_glDepthMask
extern "C" void APIENTRY (*glad_glDisable)(GLenum cap);
#define glDisable glad_glDisable
extern "C" void APIENTRY (*glad_glDrawArrays)(GLenum mode, GLint first, GLsizei count);
#define glDrawArrays glad_glDrawArrays
extern "C" void APIENTRY (*glad_glDrawArraysInstanced)(GLenum mode, GLint first, GLsizei count, GLsizei instancecount);
#define glDrawArraysInstanced glad_glDrawArraysInstanced
extern "C" void APIENTRY (*glad_glDrawElementsInstanced)(GLenum mode, GLsizei count, GLenum type, const GLvoid *indices, GLsizei instancecount);
#define glDrawElementsInstanced glad_glDrawElementsInstanced
extern "C" void APIENTRY (*glad_glDrawElementsInstancedBaseVertex)(GLenum mode, GLsizei count, GLenum type, const GLvoid *indices, GLsizei instancecount, GLint basevertex);
#define glDrawElementsInstancedBaseVertex glad_glDrawElementsInstancedBaseVertex
extern "C" void APIENTRY (*glad_glEnable)(GLenum cap);
#define glEnable glad_glEnable
extern "C" void APIENTRY (*glad_glEnableVertexAttribArray)(GLuint index);
#define glEnableVertexAttribArray glad_glEnableVertexAttribArray
extern "C" void APIENTRY (*glad_glFramebufferRenderbuffer)(GLenum target, GLenum attachment, GLenum renderbuffertarget, GLuint renderbuffer);
#define glFramebufferRenderbuffer glad_glFramebufferRenderbuffer
extern "C" void APIENTRY (*glad_glFramebufferTexture2D)(GLenum target, GLenum attachment, GLenum textarget, GLuint texture, GLint level);
#define glFramebufferTexture2D glad_glFramebufferTexture2D
extern "C" void APIENTRY (*glad_glGenBuffers)(GLsizei n, GLuint *buffers);
#define glGenBuffers glad_glGenBuffers
extern "C" void APIENTRY (*glad_glGenFramebuffers)(GLsizei n, GLuint *framebuffers);
#define glGenFramebuffers glad_glGenFramebuffers
extern "C" void APIENTRY (*glad_glGenRenderbuffers)(GLsizei n, GLuint *renderbuffers);
#define glGenRenderbuffers glad_glGenRenderbuffers
extern "C" void APIENTRY (*glad_glGenTextures)(GLsizei n, GLuint *textures);
#define glGenTextures glad_glGenTextures
extern "C" void APIENTRY (*glad_glGenVertexArrays)(GLsizei n, GLuint *arrays);
#define glGenVertexArrays glad_glGenVertexArrays
extern "C" GLenum APIENTRY (*glad_glGetError)(void);
#define glGetError glad_glGetError
extern "C" void APIENTRY (*glad_glGetIntegerv)(GLenum pname, GLint *params);
#define glGetIntegerv glad_glGetIntegerv
extern "C" GLint APIENTRY (*glad_glGetUniformLocation)(GLuint program, const GLchar *name);
#define glGetUniformLocation glad_glGetUniformLocation
extern "C" GLvoid* APIENTRY (*glad_glMapBufferRange)(GLenum target, GLintptr offset, GLsizeiptr length, GLbitfield access);
#define glMapBufferRange glad_glMapBufferRange
extern "C" void APIENTRY (*glad_glPixelStorei)(GLenum pname, GLint param);
#define glPixelStorei glad_glPixelStorei
extern "C" void APIENTRY (*glad_glPolygonOffset)(GLfloat factor, GLfloat units);
#define glPolygonOffset glad_glPolygonOffset
extern "C" void APIENTRY (*glad_glReadPixels)(GLint x, GLint y, GLsizei width, GLsizei height, GLenum format, GLenum type, GLvoid *pixels);
#define glReadPixels glad_glReadPixels
extern "C" void APIENTRY (*glad_glRenderbufferStorageMultisample)(GLenum target, GLsizei samples, GLenum internalformat, GLsizei width, GLsizei height);
#define glRenderbufferStorageMultisample glad_glRenderbufferStorageMultisample
extern "C" void APIENTRY (*glad_glTexImage2D)(GLenum target, GLint level, GLint internalformat, GLsizei width, GLsizei height, GLint border, GLenum format, GLenum type, const GLvoid *pixels);
#define glTexImage2D glad_glTexImage2D
extern "C" void APIENTRY (*glad_glTexImage3D)(GLenum target, GLint level, GLint internalformat, GLsizei width, GLsizei height, GLsizei depth, GLint border, GLenum format, GLenum type, const GLvoid *pixels);
#define glTexImage3D glad_glTexImage3D
extern "C" void APIENTRY (*glad_glTexParameterf)(GLenum target, GLenum pname, GLfloat param);
#define glTexParameterf glad_glTexParameterf
extern "C" void APIENTRY (*glad_glTexParameteri)(GLenum target, GLenum pname, GLint param);
#define glTexParameteri glad_glTexParameteri
extern "C" void APIENTRY (*glad_glTexSubImage3D)(GLenum target, GLint level, GLint xoffset, GLint yoffset, GLint zoffset, GLsizei width, GLsizei height, GLsizei depth, GLenum format, GLenum type, const GLvoid *pixels);
#define glTexSubImage3D glad_glTexSubImage3D
extern "C" void APIENTRY (*glad_glUniform1f)(GLint location, GLfloat v0);
#define glUniform1f glad_glUniform1f
extern "C" void APIENTRY (*glad_glUniform1fv)(GLint location, GLsizei count, const GLfloat *value);
#define glUniform1fv glad_glUniform1fv
extern "C" void APIENTRY (*glad_glUniform1i)(GLint location, GLint v0);
#define glUniform1i glad_glUniform1i
extern "C" void APIENTRY (*glad_glUniform2f)(GLint location, GLfloat v0, GLfloat v1);
#define glUniform2f glad_glUniform2f
extern "C" void APIENTRY (*glad_glUniform2fv)(GLint, GLsizei, const GLfloat *);
#define glUniform2fv glad_glUniform2fv
extern "C" void APIENTRY (*glad_glUniform3f)(GLint location, GLfloat v0, GLfloat v1, GLfloat v2);
#define glUniform3f glad_glUniform3f
extern "C" void APIENTRY (*glad_glUniform3fv)(GLint location, GLsizei count, const GLfloat *value);
#define glUniform3fv glad_glUniform3fv
extern "C" void APIENTRY (*glad_glUniform4f)(GLint location, GLfloat v0, GLfloat v1, GLfloat v2, GLfloat v3);
#define glUniform4f glad_glUniform4f
extern "C" void APIENTRY (*glad_glUniform4fv)(GLint location, GLsizei count, const GLfloat *value);
#define glUniform4fv glad_glUniform4fv
extern "C" void APIENTRY (*glad_glUniformMatrix4fv)(GLint location, GLsizei count, GLboolean transpose, const GLfloat *value);
#define glUniformMatrix4fv glad_glUniformMatrix4fv
extern "C" GLboolean APIENTRY (*glad_glUnmapBuffer)(GLenum target);
#define glUnmapBuffer glad_glUnmapBuffer
extern "C" void APIENTRY (*glad_glUseProgram)(GLuint program);
#define glUseProgram glad_glUseProgram
extern "C" void APIENTRY (*glad_glVertexAttribDivisor)(GLuint index, GLuint divisor);
#define glVertexAttribDivisor glad_glVertexAttribDivisor
extern "C" void APIENTRY (*glad_glVertexAttribPointer)(GLuint index, GLint size, GLenum type, GLboolean normalized, GLsizei stride, const GLvoid *pointer);
#define glVertexAttribPointer glad_glVertexAttribPointer
extern "C" void APIENTRY (*glad_glViewport)(GLint x, GLint y, GLsizei width, GLsizei height);
#define glViewport glad_glViewport
extern "C" GLenum APIENTRY (*glad_glClientWaitSync)(GLsync sync, GLbitfield flags, GLuint64 timeout);
#define glClientWaitSync glad_glClientWaitSync
extern "C" void APIENTRY (*glad_glDeleteSync)(GLsync sync);
#define glDeleteSync glad_glDeleteSync
extern "C" GLsync APIENTRY (*glad_glFenceSync)(GLenum condition, GLbitfield flags);
#define glFenceSync glad_glFenceSync
extern "C" void APIENTRY (*glad_glMultiDrawElements)(GLenum mode, const GLsizei *count, GLenum type, const void *const *indices, GLsizei drawcount);
#define glMultiDrawElements glad_glMultiDrawElements
