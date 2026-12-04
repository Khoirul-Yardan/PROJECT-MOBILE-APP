/// Menjalankan pekerjaan berkunci sama secara berurutan.
///
/// Kenapa ada: menyimpan transkrip = hapus baris lama lalu tulis ulang. Dua
/// penyimpanan yang berjalan bersamaan (tombol "Tukar peran" diketuk dua kali
/// dalam 0,6 detik) membuat keduanya menghapus lebih dulu lalu keduanya
/// menulis, sehingga tiap ucapan tersimpan dua kali.
class SerialQueue {
  final Map<String, Future<void>> _tails = {};

  Future<T> run<T>(String key, Future<T> Function() task) {
    final result = (_tails[key] ?? Future<void>.value()).then((_) => task());
    // Kegagalan satu pekerjaan tidak boleh memacetkan antrean berikutnya.
    late final Future<void> tail;
    tail = result.then<void>((_) {}, onError: (Object _) {}).whenComplete(() {
      if (identical(_tails[key], tail)) _tails.remove(key);
    });
    _tails[key] = tail;
    return result;
  }
}
