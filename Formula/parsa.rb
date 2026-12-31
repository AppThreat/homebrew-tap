class Parsa < Formula
  desc "Standalone parsers that complement the atom project"
  homepage "https://github.com/AppThreat/atom-parsetools"
  version "2.0.12"
  license "MIT"

  on_macos do
    depends_on macos: :ventura

    on_arm do
      url "https://github.com/AppThreat/atom-parsetools/releases/download/v#{version}/parsa-darwin-arm64"
      sha256 "e2b8f525ec5e47cefb4673efd04dc3d21f4fd9ef88a4fe4c8ee824cf656ec4eb"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/AppThreat/atom-parsetools/releases/download/v#{version}/parsa-linux-arm64"
      sha256 "99391ab3b26cfe7947d7acf8efc3545d86351808f7db8e3784c30820b11eabac"
    end
    on_intel do
      url "https://github.com/AppThreat/atom-parsetools/releases/download/v#{version}/parsa-linux-amd64"
      sha256 "17bb42fe3bbc939231969637299abb0369852528d24d6f1d9fe5e5dc010094e8"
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
