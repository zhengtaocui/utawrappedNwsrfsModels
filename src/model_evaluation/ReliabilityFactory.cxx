//------------------------------------------------------------------------------
// ReliabilityFactory - the Reliability factory 
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:	This class basically defines the Reliability factory.
//------------------------------------------------------------------------------
// History:
// 
// 7 Feb 2025   Zhengtao Cui University of Texas at Arlington	
//					Created initial version.
//------------------------------------------------------------------------------
//
//

#include <memory>
#include "ReliabilityFactory.h"
#include "Reliability.h"

std::unique_ptr<Evaluation> 
      ReliabilityFactory::createEvaluation() const
{

      return std::make_unique<Reliability>();
}

ReliabilityFactory* ReliabilityFactory::clone() const
{
      return new ReliabilityFactory();
}
