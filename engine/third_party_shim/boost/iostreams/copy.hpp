// Stub boost::iostreams HANYA untuk mengompilasi environment Surakarta MiniZero
// di luar container (E7.1). Fungsi gzip MiniZero tidak dipanggil oleh perft/dump;
// jika dipanggil, stub ini menghentikan program agar tidak diam-diam salah.
#pragma once
#include <cstddef>
#include <cstdlib>
#include <cstdio>
namespace boost { namespace iostreams {
struct input {}; struct output {};
struct gzip_compressor {}; struct gzip_decompressor {};
template <class C> struct basic_array_source { basic_array_source(const C*, std::size_t) {} };
template <class M> struct filtering_streambuf { template <class T> void push(T&&) {} };
[[noreturn]] inline void stub_called() { std::fprintf(stderr, "boost::iostreams stub dipanggil\n"); std::abort(); }
template <class A, class B> void copy(A&&, B&&) { stub_called(); }
template <class T> void close(T&) { stub_called(); }
}}
