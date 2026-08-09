from voca_market.validation.cli import build_parser


def test_required_cli_arguments_parse():
    args = build_parser().parse_args([
        "--year", "2007", "--metadata-csv", "data/master/metadata_master.csv",
        "--project-root", ".", "--thumbnail-dir", "data/raw/thumbnail/2007",
        "--audio-dir", "data/raw/audio/2007", "--report-dir", "outputs/report",
        "--expected-count", "100", "--min-thumbnail-bytes", "1024",
        "--min-audio-bytes", "10240",
    ])
    assert args.year == 2007
    assert args.command_timeout == 120.0
