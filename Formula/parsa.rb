class Parsa < Formula
  desc "Standalone parsers that complement the atom project"
  homepage "https://github.com/AppThreat/atom-parsetools"
  version "2.1.0"
  license "MIT"

  on_macos do
    depends_on macos: :ventura

    on_arm do
      url "https://github.com/AppThreat/atom-parsetools/releases/download/v#{version}/parsa-darwin-arm64"
      sha256 "7c53b8e77fabb53da951962975b9699bcfff2c59ea71bd22fe46f57c5ae7c37b"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/AppThreat/atom-parsetools/releases/download/v#{version}/parsa-linux-arm64"
      sha256 "72a3188d7d40e2f11a273a3454b09162f8bda4562fdd3aebf065c3fd36122935"
    end
    on_intel do
      url "https://github.com/AppThreat/atom-parsetools/releases/download/v#{version}/parsa-linux-amd64"
      sha256 "12d427c7bd7be2b6fca91ebfe580d443e656bb60beba14a02a9d73fc1c948edf"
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
