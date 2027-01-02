class Parsa < Formula
  desc "Standalone parsers that complement the atom project"
  homepage "https://github.com/AppThreat/atom-parsetools"
  version "2.1.1"
  license "MIT"

  on_macos do
    depends_on macos: :ventura

    on_arm do
      url "https://github.com/AppThreat/atom-parsetools/releases/download/v#{version}/parsa-darwin-arm64"
      sha256 "a01944d16f645d57a1443ba174e6a214b2503a1f282b903b54907faa2a267aa9"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/AppThreat/atom-parsetools/releases/download/v#{version}/parsa-linux-arm64"
      sha256 "8d542969595b212656caff73a8c64ba0f5df463a8010c8bdc1665df515614e8c"
    end
    on_intel do
      url "https://github.com/AppThreat/atom-parsetools/releases/download/v#{version}/parsa-linux-amd64"
      sha256 "5b5dbc239abe93b0ddaae7b72a082bf538c1471cc922bf14205634dd2853418c"
    end
  end

  def install
    binary = if OS.mac?
      "parsa-darwin-arm64"
    elsif Hardware::CPU.intel?
      "parsa-linux-amd64"
    else
      "parsa-linux-arm64"
    end
    bin.install binary => "parsa"
  end

  test do
    system "#{bin}/parsa", "--help"
  end
end
