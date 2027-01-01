from knowledgehub.modules.ingestion.services.chunking import CHUNK_WORDS, split_pages


def test_rows_of_a_table_stay_on_their_own_lines():
    page = "Khóa học   Tháng\r\nAn toàn thông tin\t1\n\n\nKỹ năng quản lý 3  "

    assert split_pages([page]) == [(1, "Khóa học Tháng\nAn toàn thông tin 1\nKỹ năng quản lý 3")]


def test_empty_pages_are_skipped_and_long_pages_are_cut():
    pieces = split_pages([" \n ", "chữ " * (CHUNK_WORDS + 10)])

    assert [number for number, _ in pieces] == [2, 2]
    assert len(pieces[0][1].split()) == CHUNK_WORDS
